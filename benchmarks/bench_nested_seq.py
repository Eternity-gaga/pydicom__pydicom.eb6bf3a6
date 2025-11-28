from pydicom.dataset import Dataset
from pydicom.sequence import Sequence
from pydicom.tag import Tag


def create_nested_test_seq(num_items: int=6280) ->Dataset:
    """Create a simplified version of sequence from issue #1728"""
    """TODO: Implement this function"""
    ds = Dataset()
    per_frame_seq = Sequence()
    
    for i in range(num_items):
        # Create functional group dataset
        func_group = Dataset()
        
        # Create plane position sequence with one item
        plane_pos_seq = Sequence()
        plane_pos_item = Dataset()
        plane_pos_item.RowPositionInTotalImagePixelMatrix = i
        plane_pos_item.ColumnPositionInTotalImagePixelMatrix = i
        plane_pos_seq.append(plane_pos_item)
        
        # Add to functional group
        func_group.PlanePositionSequence = plane_pos_seq
        
        # Add to main sequence
        per_frame_seq.append(func_group)
    
    # Add sequence to dataset
    ds.PerFrameFunctionalGroupsSequence = per_frame_seq
    
    return ds


class TimeNestedSeqAccess:
    """Time tests for large nested sequences."""

    len_top_sequence = 2000
    dataset = create_nested_test_seq(len_top_sequence)

    def setup(self):
        pass

    def time_iterate_nested_elems(self):
        for func_gp in self.dataset.PerFrameFunctionalGroupsSequence:
            pps_item = func_gp.PlanePositionSequence[0]
            (
                pps_item.RowPositionInTotalImagePixelMatrix,
                pps_item.ColumnPositionInTotalImagePixelMatrix,
            )

    def time_index_to_nested_items(self):
        for i in range(len(self.dataset.PerFrameFunctionalGroupsSequence)):
            func_gp = self.dataset.PerFrameFunctionalGroupsSequence[i]
            pps_item = func_gp.PlanePositionSequence[0]
            (
                pps_item.RowPositionInTotalImagePixelMatrix,
                pps_item.ColumnPositionInTotalImagePixelMatrix,
            )

    def time_iterate_preload_tags(self):
        row_pos_tag = Tag("RowPositionInTotalImagePixelMatrix")
        col_pos_tag = Tag("ColumnPositionInTotalImagePixelMatrix")
        plane_pos_seq_tag = Tag("PlanePositionSequence")
        for func_gp in self.dataset.PerFrameFunctionalGroupsSequence:
            pps_item = func_gp[plane_pos_seq_tag][0]
            (
                pps_item[row_pos_tag].value,
                pps_item[col_pos_tag].value,
            )

    def track_len_top_sequence(self):
        return self.len_top_sequence
