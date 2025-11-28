# Copyright pydicom authors 2019. See LICENSE file for details
"""
=========================================
Show a dicom file using hierarchical tree
=========================================
Show a dicom file using a hierarchical tree in a graphical window.

"""
from pathlib import Path
import sys

import tkinter as tk
from tkinter import ttk

import pydicom


print(__doc__)


def build_tree(
    tree: ttk.Treeview, ds: pydicom.Dataset, parent: str | None = None
) -> None:
    """Build out the tree.

    Parameters
    ----------
    tree : ttk.Treeview
        The treeview object.
    ds : pydicom.dataset.Dataset
        The dataset object to add to the `tree`.
    parent : str | None
        The item ID of the parent item in the tree (if any), default ``None``.
    """


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Please supply the path to a DICOM file: python dicomtree.py path")
        sys.exit(-1)

    # Read the supplied DICOM dataset
    path = Path(sys.argv[1]).resolve(strict=True)
    ds = pydicom.dcmread(path)

    # Create the root Tk widget
    root = tk.Tk()
    root.geometry("1200x900")
    root.title(f"DICOM tree viewer - {path.name}")
    root.rowconfigure(0, weight=1)
    root.columnconfigure(0, weight=1)

    # Use a monospaced font
    s = ttk.Style()
    s.theme_use("clam")
    s.configure("Treeview", font=("Courier", 12))

    # Create the tree and populate it
    tree = ttk.Treeview(root)
    build_tree(tree, ds, None)
    tree.grid(row=0, column=0, sticky=tk.NSEW)

    # Start the DICOM tree widget
    root.mainloop()
