import os

from lf_asv_formatter.simple_formatter import SimpleFormatter
from lf_asv_formatter.tabulate_formatter import TabulateFormatter


def get_test_files(folder):
    """Gets test files in folder."""
    original_output = os.path.join(folder, "original_output")
    original_output_verbose = os.path.join(folder, "original_output_verbose")
    expected_output = os.path.join(folder, "expected_output")
    expected_output_verbose = os.path.join(folder, "expected_output_verbose")
    return (
        original_output,
        original_output_verbose,
        expected_output,
        expected_output_verbose,
    )


def test_rewrite_file_simple(assert_text_file_matches, tmp_path, test_data_simple_dir):
    """Confirm that we write out the file with the expected format using the simple formatter."""
    (
        original_output,
        original_output_verbose,
        expected_output,
        expected_output_verbose,
    ) = get_test_files(test_data_simple_dir)
    output_file = os.path.join(tmp_path, "output_file")
    # If the output is non-verbose
    SimpleFormatter(original_output, output_file).rewrite_file()
    assert_text_file_matches(output_file, expected_output)
    # If the output is verbose
    SimpleFormatter(original_output_verbose, output_file).rewrite_file()
    assert_text_file_matches(output_file, expected_output_verbose)


def test_rewrite_file_tabulate(assert_text_file_matches, tmp_path, test_data_tabulate_dir):
    """Confirm that we write out the file with the expected GitHub formatting using tabulate."""
    (
        original_output,
        original_output_verbose,
        expected_output,
        expected_output_verbose,
    ) = get_test_files(test_data_tabulate_dir)
    output_file = os.path.join(tmp_path, "output_file")
    # If the output is non-verbose
    TabulateFormatter(original_output, output_file).rewrite_file()
    assert_text_file_matches(output_file, expected_output)
    # If the output is verbose
    TabulateFormatter(original_output_verbose, output_file).rewrite_file()
    assert_text_file_matches(output_file, expected_output_verbose)


def test_simple_formatter_with_tags(assert_text_file_matches, test_data_simple_dir, tmp_path):
    """Confirms that we can write out the expected table, extracting the branch / version tags"""
    original_output_with_tags = os.path.join(test_data_simple_dir, "original_output_with_tags")
    expected_output_with_tags = os.path.join(test_data_simple_dir, "expected_output_with_tags")
    output_file = os.path.join(tmp_path, "output_file")
    SimpleFormatter(original_output_with_tags, output_file).rewrite_file()
    assert_text_file_matches(output_file, expected_output_with_tags)


def test_simple_formatter_keeps_failures_before_clipping(tmp_path):
    """A failure after the first ten results must still appear in the summary."""
    output = tmp_path / "output"
    normal = [f"| 50ms | 44ms | ~0.88 | bench.time_{i} |\n" for i in range(10)]
    output.write_text(
        "\nAll benchmarks:\n\n"
        "| Change | Before | After | Ratio | Benchmark |\n"
        "|--------|--------|-------|-------|-----------|\n"
        + "".join("|   " + row for row in normal)
        + "| x | 3ms | failed | n/a | bench.broken |\n",
        encoding="utf-8",
    )
    SimpleFormatter(output, output).rewrite_file()
    assert output.read_text(encoding="utf-8") == (
        "| Before | After | Ratio | Benchmark |\n"
        "|--------|-------|-------|-----------|\n"
        "| 3ms | failed | n/a | bench.broken |\n" + "".join(normal[:9])
    )


def test_simple_formatter_preserves_order_within_groups():
    """Only the Before and After cells indicate failure, even without a Change column."""
    header = "| Before | After | Ratio | Benchmark |\n"
    separator = "|--------|-------|-------|-----------|\n"
    first = "| 50ms | 44ms | ~0.88 | failed |\n"
    broken = "| 3ms | failed | n/a | bench.broken |\n"
    second = "| 1ms | 2ms | 2.00 | bench.other |\n"
    recovered = "| failed | 4ms | n/a | bench.recovered |\n"
    rows = [header, separator, first, broken, second, recovered]
    formatted = SimpleFormatter().format_asv_table_from_file(rows)
    assert formatted == header + separator + broken + recovered + first + second


def test_simple_formatter_limits_failed_rows():
    """Even when every benchmark fails, keep only the first ten results."""
    header = "| Before | After | Ratio | Benchmark |\n"
    separator = "|--------|-------|-------|-----------|\n"
    failures = [f"| 1ms | failed | n/a | bench.time_{i} |\n" for i in range(11)]
    formatted = SimpleFormatter().format_asv_table_from_file([header, separator, *failures])
    assert formatted == header + separator + "".join(failures[:10])
