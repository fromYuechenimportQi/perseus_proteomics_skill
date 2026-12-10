"""Parameters for explicit sample grouping and a single Perseus contrast."""

from session_xml import (
    choice_branches,
    element,
    multi_choice,
    parameter,
    parameter_group,
    parameters,
    single_choice,
)


def categorical_annotation(sample_groups, *, row_name="Group"):
    """Map every quantitative column to one category for the annotation row."""
    if not sample_groups or not row_name.strip() or any(c in row_name for c in "\t\r\n"):
        raise ValueError("Grouping needs a name and an explicit sample-to-group mapping.")
    for label in sample_groups.values():
        if not label or label != label.strip() or any(c in label for c in ";\t\r\n"):
            raise ValueError("Group labels must be nonempty and trimmed, with no semicolons, tabs, or line breaks.")

    result = parameters()
    create, *_ = choice_branches(
        parameter_group(result), "Action", 0,
        ("Create", "Create from experiment name", "Edit", "Rename", "Delete",
         "Write template file", "Read from file"),
    )
    parameter(create, "StringParamWf", "Row name", row_name)
    values = parameter(create, "DictionaryStringValueParamWf", "Values", assembly="BaseLib")
    dictionary = element(values.find("Value"), "Dictionary")
    for column, label in sample_groups.items():
        item = element(dictionary, "Item")
        element(element(item, "Key"), "string", column)
        element(element(item, "Value"), "string", label)
    return result


def valid_values(min_valid, *, mode="each-group", row_name="Group"):
    """Keep rows meeting a minimum measured-value count before any imputation."""
    modes = {"total": 0, "each-group": 1, "any-group": 2}
    if not isinstance(min_valid, int) or isinstance(min_valid, bool) or min_valid < 1:
        raise ValueError("The minimum number of valid values must be a positive integer.")
    if mode not in modes:
        raise ValueError("Valid-value mode must be total, each-group, or any-group.")
    result = parameters()
    group = parameter_group(result)
    number, percentage = choice_branches(group, "Min. valids", 0, ("Number", "Percentage"))
    parameter(number, "IntParamWf", "Min. number of values", min_valid)
    parameter(percentage, "IntParamWf", "Min. percentage of values", 70)
    _, each, any_group = choice_branches(
        group, "Mode", modes[mode], ("In total", "In each group", "In at least one group"),
    )
    for branch in (each, any_group):
        single_choice(branch, "Grouping", 0, (row_name,))
    values = choice_branches(
        group, "Values should be", 0,
        ("Valid", "Greater than", "Greater or equal", "Less than", "Less or equal", "Between", "Outside"),
    )
    for branch in (values[1], values[2], values[5], values[6]):
        parameter(branch, "DoubleParamWf", "Minimum", 0)
    for branch in (values[3], values[4], values[5], values[6]):
        parameter(branch, "DoubleParamWf", "Maximum", 0)
    single_choice(group, "Filter mode", 0, ("Reduce matrix", "Add categorical row", "Split Matrix"))
    return result


def _boolean_branch(group, name, enabled):
    param = parameter(group, "BoolWithSubParamsWf", name, str(enabled).lower(), assembly="BaseLib")
    element(element(param, "SubParamsFalse"), "Parameters")
    return parameter_group(element(element(param, "SubParamsTrue"), "Parameters"))


def two_sample_tests(sample_groups, treatment, control, *, row_name="Group", test="welch", fdr=0.05):
    """Test treatment minus control using a two-sided unpaired t-test with BH FDR."""
    method_indices = {"student": 0, "welch": 1}
    if test not in method_indices:
        raise ValueError("The test must be student or welch.")
    if not 0 < fdr <= 1:
        raise ValueError("FDR must be greater than zero and no greater than one.")
    # Perseus enumerates distinct labels in the order of first occurrence across columns.
    labels = tuple(dict.fromkeys(sample_groups.values()))
    if treatment == control or treatment not in labels or control not in labels:
        raise ValueError("Treatment and control must be two different labels in the sample mapping.")
    for label in (treatment, control):
        if sum(group == label for group in sample_groups.values()) < 2:
            raise ValueError(f"Group {label!r} needs at least two sample columns for a t-test.")

    result = parameters()
    group = parameter_group(result)
    (grouping,) = choice_branches(group, "Grouping", 0, (row_name,))
    right_index = labels.index(treatment)
    left_index = labels.index(control)
    multi_choice(grouping, "First group (right)", (right_index,), labels).set("Repeats", "true")
    individual, single, _ = choice_branches(
        grouping, "Second groups mode", 0,
        ("Specify individual groups", "Single control group", "Complement"),
    )
    multi_choice(individual, "Second group (left)", (left_index,), labels).set("Repeats", "true")
    single_choice(single, "Second group (left)", left_index, labels)
    for branch in (individual, single):
        parameter(branch, "BoolParamWf", "Paired", "false")

    methods = choice_branches(
        group, "Test", method_indices[test], ("Student's T-test", "Welch's T-test"),
    )
    for branch in methods:
        parameter(branch, "DoubleParamWf", "S0", 0)
        single_choice(branch, "Side", 0, ("Both", "Right", "Left"))

    # Preserve rows while testing only proteins with at least two observations per group.
    valid_filter = _boolean_branch(group, "Valid value filter", True)
    parameter(valid_filter, "IntParamWf", "Min. number of valid values", 2)
    parameter(valid_filter, "IntParamWf", "Min. percentage of valid values", 0)
    filter_modes = ("In total", "In both groups", "In at least one group",
                    "In the first group", "In the second group")
    single_choice(valid_filter, "Min. number mode", 1, filter_modes)
    single_choice(valid_filter, "Min. percentage mode", 1, filter_modes)

    p_value, bh, permutations = choice_branches(
        group, "Use for truncation", 1,
        ("p-value", "Benjamini-Hochberg FDR", "Permutation-based FDR"),
    )
    parameter(p_value, "DoubleParamWf", "Threshold p-value", 0.05)
    for branch in (bh, permutations):
        parameter(branch, "DoubleParamWf", "FDR", fdr)
        parameter(branch, "BoolParamWf", "Report q-value", "true")
    parameter(permutations, "IntParamWf", "Number of randomizations", 250)
    single_choice(permutations, "Preserve grouping in randomizations", 0, ("<None>", row_name))

    combined_score = _boolean_branch(group, "Calculate combined score", False)
    single_choice(combined_score, "Mode", 0, ("Product", "Best"))
    parameter(combined_score, "BoolParamWf", "Combined q-value", "true")
    parameter(group, "BoolParamWf", "-Log10 p-value", "false")
    parameter(group, "StringParamWf", "Suffix", "")
    return result
