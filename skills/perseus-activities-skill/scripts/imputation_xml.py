"""Build Parameters for the two Perseus 3.0.1.0 Imputation menu activities."""

import math

from session_xml import multi_choice, parameter, parameter_group, parameters, single_choice


NORMAL = "Replace missing values from normal distribution"
CONSTANT = "Replace missing values by constant"
MODES = ("Total matrix", "Separately for each column")


def _select_columns(group, columns, selected):
    columns = list(columns)
    selected = columns if selected is None else list(selected)
    if not columns or len(columns) != len(set(columns)):
        raise ValueError("Supply the unique expression columns in their current matrix order.")
    if not selected or len(selected) != len(set(selected)) or set(selected) - set(columns):
        raise ValueError("Select one or more unique expression columns from the current matrix.")
    multi_choice(group, "Columns", [columns.index(name) for name in selected], columns)


def normal_distribution(columns, selected=None, *, width=0.3, down_shift=1.8, mode="per-column"):
    """Fill missing values in selected expression columns from a shifted normal distribution."""
    mode_index = {"total": 0, "per-column": 1}
    if mode not in mode_index:
        raise ValueError("Normal imputation mode must be total or per-column.")
    if not math.isfinite(width) or width < 0 or not math.isfinite(down_shift):
        raise ValueError("Width must be finite and nonnegative. Down shift must be finite.")
    result = parameters()
    group = parameter_group(result)
    parameter(group, "DoubleParamWf", "Width", width)
    parameter(group, "DoubleParamWf", "Down shift", down_shift)
    single_choice(group, "Mode", mode_index[mode], MODES)
    _select_columns(group, columns, selected)
    return result


def constant(columns, selected=None, *, value=0):
    """Fill missing values in selected expression columns with a finite constant."""
    if not math.isfinite(value):
        raise ValueError("The imputation constant must be finite.")
    result = parameters()
    group = parameter_group(result)
    parameter(group, "DoubleParamWf", "Value", value)
    _select_columns(group, columns, selected)
    return result
