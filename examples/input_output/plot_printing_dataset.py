"""
==========================================
Format the output of the data set printing
==========================================

This example illustrates how to print the data set in your own format.

"""

# authors : Guillaume Lemaitre <g.lemaitre58@gmail.com>
# license : MIT

from pydicom import examples

print(__doc__)


def myprint(ds, indent=0):
    """Go through all items in the dataset and print them with custom format

    Modelled after Dataset._pretty_str()
    """
    indent_str = "   " * indent
    next_indent = indent + 1
    
    for elem in ds:
        if elem.VR == "SQ":  # Handle sequence
            print("{}{} {} {}:".format(
                indent_str, elem.tag, elem.VR, elem.name))
            for item in elem.value:
                myprint(item, next_indent)
                print(indent_str + "   ---")  # Separator between items
        else:  # Handle regular data element
            print("{}{} {} {}: {}".format(
                indent_str, elem.tag, elem.VR, elem.name, elem.value))


ds = examples.mr
myprint(ds)
