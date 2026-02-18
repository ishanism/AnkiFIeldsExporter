import unittest

from ankifieldsexporter.template_engine import RenderContext, render_template, validate_template


class TemplateEngineTests(unittest.TestCase):
    def test_validate_template_success(self):
        errors = validate_template(
            "<WORD> <Field:Front> <Metric:CardState>",
            available_fields={"Front"},
            available_metrics={"CardState"},
        )
        self.assertEqual(errors, [])

    def test_validate_template_unknown_field(self):
        errors = validate_template(
            "<Field:Unknown>",
            available_fields={"Front"},
            available_metrics={"CardState"},
        )
        self.assertEqual(errors, ["Unknown field token <Field:Unknown>."])

    def test_render_template(self):
        result = render_template(
            "<WORD>\n<Field:Sentence>\n<Metric:LineEstimate>",
            RenderContext(
                word="sein",
                fields={"Sentence": "Ich bin da."},
                metrics={"LineEstimate": 1},
            ),
            trim_empty_lines=True,
        )
        self.assertEqual(result, "sein\nIch bin da.\n1")


if __name__ == "__main__":
    unittest.main()
