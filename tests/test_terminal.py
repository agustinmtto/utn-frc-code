import unittest
from io import StringIO
from unittest.mock import Mock, patch

from rich.console import Console
from coder.terminal import run_terminal, safe_text, show_welcome


class TerminalTests(unittest.TestCase):
    def terminal(self, commands, executor):
        output = StringIO()
        console = Console(file=output, width=80, color_system=None)
        with patch("coder.terminal.ask", side_effect=commands):
            run_terminal(executor=executor, console=console)
        return output.getvalue()

    def test_multiple_tasks_and_commands(self):
        def execute(prompt):
            print(f"Log interno: {prompt}")
            return "print(42)\n# Salida del código\n42"

        executor = Mock(side_effect=execute)
        output = self.terminal(["/help", "", "Primera consigna", "/logs", "Segunda consigna", "/exit"], executor)
        self.assertEqual([call.args[0] for call in executor.call_args_list], ["Primera consigna", "Segunda consigna"])
        self.assertIn("UTN FRC", output)
        self.assertIn("RESULTADO PYTHON", output)
        self.assertIn("Log interno: Primera consigna", output)
        self.assertIn("Sesión finalizada", output)

    def test_error_does_not_end_session(self):
        executor = Mock(side_effect=[RuntimeError("Fallo de prueba"), "print(1)"])
        output = self.terminal(["fallar", "otra consigna", "/exit"], executor)
        self.assertIn("Fallo de prueba", output)
        self.assertIn("RESULTADO PYTHON", output)
        self.assertEqual(executor.call_count, 2)

    def test_key_redaction(self):
        self.assertNotIn("sk-proj-test-key", safe_text("Error: sk-proj-test-key"))

    def test_welcome_fits_common_terminal_widths(self):
        for width in (48, 80, 108, 140):
            output = StringIO()
            console = Console(file=output, width=width, height=32, color_system=None)
            show_welcome(console)
            lines = output.getvalue().splitlines()
            self.assertIn("Presioná Enter para continuar", output.getvalue())
            self.assertTrue(all(len(line) <= width for line in lines))
            self.assertTrue(any("█" in line for line in lines))

    def test_interactive_welcome_waits_for_enter(self):
        output = StringIO()
        console = Console(file=output, width=100, force_terminal=True, color_system=None)
        executor = Mock()
        with patch("coder.terminal.sys.stdin.isatty", return_value=True), \
             patch.object(console, "input", return_value="") as enter, \
             patch("coder.terminal.ask", return_value="/exit"):
            run_terminal(executor=executor, console=console)
        enter.assert_called_once_with()
        executor.assert_not_called()


if __name__ == "__main__":
    unittest.main()
