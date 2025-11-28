# Copyright 2008-2021 pydicom authors. See LICENSE file for details.
"""Methods for converting Datasets and DataElements to/from json"""

import base64
from inspect import signature
from typing import TypeAlias, Any, cast, TYPE_CHECKING
from collections.abc import Callable

from pydicom.misc import warn_and_log
from pydicom.valuerep import FLOAT_VR, INT_VR, VR

if TYPE_CHECKING:  # pragma: no cover
    from pydicom.dataset import Dataset


JSON_VALUE_KEYS = ("Value", "BulkDataURI", "InlineBinary")


def convert_to_python_number(value: Any, vr: str) -> Any:
    """When possible convert numeric-like values to either ints or floats
    based on their value representation.

    Parameters
    ----------
    value : Any
        Value of the data element.
    vr : str
        Value representation of the data element.

    Returns
    -------
    Any

        * If `value` is empty then returns the `value` unchanged.
        * If `vr` is an integer-like VR type then returns ``int`` or
          ``List[int]``
        * If `vr` is a float-like VR type then returns ``float`` or
          ``List[float]``
        * Otherwise returns `value` unchanged

    """
    from pydicom.dataelem import empty_value_for_VR

    if value is None or "":
        return value

    number_type: type[int] | type[float] | None = None
    if vr in (INT_VR - {VR.AT}) | {VR.US_SS}:
        number_type = int
    if vr in FLOAT_VR:
        number_type = float

    if number_type is None:
        return value

    if isinstance(value, list | tuple):
        return [
            number_type(v) if v is not None else empty_value_for_VR(vr) for v in value
        ]

    return number_type(value)


OtherValueType = None | str | int | float
PNValueType = None | str | dict[str, str]
SQValueType = dict[str, Any] | None  # Recursive

ValueType: TypeAlias = PNValueType | SQValueType | OtherValueType
InlineBinaryType: TypeAlias = str | list[str]
BulkDataURIType: TypeAlias = str | list[str]

JSONValueType = list[ValueType] | InlineBinaryType | BulkDataURIType

BulkDataType = None | str | int | float | bytes
BulkDataHandlerType = Callable[[str, str, str], BulkDataType] | None


class JsonDataElementConverter:
    """Convert from a JSON struct to a :class:`DataElement`."""

    def __init__(self, dataset_class: type['Dataset'], tag: str, vr: str,
        value: JSONValueType, value_key: (str | None),
        bulk_data_uri_handler: (BulkDataHandlerType | Callable[[str],
        BulkDataType] | None)=None) ->None:
        self._dataset_class = dataset_class
        self._tag = tag
        self._vr = vr
        self._value = value
        self._value_key = value_key
        self._bulk_data_uri_handler = bulk_data_uri_handler

    def get_element_values(self) ->Any:
        if self._value_key is None:
            return None

        if self._value_key == "Value":
            if isinstance(self._value, list):
                return [self.get_regular_element_value(v) for v in self._value]
            return self.get_regular_element_value(self._value)
        elif self._value_key == "InlineBinary":
            if isinstance(self._value, list):
                return [base64.b64decode(v.encode('ascii')) for v in self._value]
            return base64.b64decode(self._value.encode('ascii'))
        elif self._value_key == "BulkDataURI":
            if self._bulk_data_uri_handler is None:
                return None
            try:
                # Try handler with tag and vr first
                sig = signature(self._bulk_data_uri_handler)
                if len(sig.parameters) == 3:
                    return self._bulk_data_uri_handler(
                        self._tag, self._vr, self._value
                    )
                # Fall back to handler with just URI
                return self._bulk_data_uri_handler(self._value)
            except Exception as exc:
                warn_and_log(
                    f"Failed to handle bulk data URI for {self._tag}: {exc}"
                )
                return None

    def get_regular_element_value(self, value: ValueType) ->Any:
        if value is None:
            return None

        if self._vr == 'PN':
            return self.get_pn_element_value(value)
        elif self._vr == 'SQ':
            if value is None:
                return None
            return self.get_sequence_item(value)
        else:
            return convert_to_python_number(value, self._vr)

    def get_sequence_item(self, value: SQValueType) ->'Dataset':
        if value is None:
            return self._dataset_class()

        dataset = self._dataset_class()
        for key, item in value.items():
            if not isinstance(item, dict):
                continue
            if 'vr' not in item:
                raise KeyError("Sequence item is missing 'vr' key")
            
            vr = item['vr']
            value_key = next((k for k in JSON_VALUE_KEYS if k in item), None)
            converter = JsonDataElementConverter(
                self._dataset_class, key, vr, item.get(value_key, None),
                value_key, self._bulk_data_uri_handler
            )
            dataset.add_new(key, vr, converter.get_element_values())
        
        return dataset

    def get_pn_element_value(self, value: (str | dict[str, str])) ->str:
        if isinstance(value, str):
            return value
        
        if not value:
            return ""
            
        components = []
        for group in ['Alphabetic', 'Ideographic', 'Phonetic']:
            if group in value and value[group]:
                components.append(value[group])
        
        return '='.join(components)
