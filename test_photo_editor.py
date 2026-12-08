"""Regressões de teclado, desfazer e gravação; executáveis sem monitor."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from PIL import Image, ImageFont
import photo_editor as editor


class Widget:
    packed = []

    def __init__(self, *args, **kwargs):
        self.options = kwargs
        self.bindings = {}
        self.value = kwargs.get("value", "")

    def pack(self, **kwargs):
        self.packed.append(self)

    def bind(self, sequence, callback):
        self.bindings[sequence] = callback

    def config(self, **kwargs):
        self.options.update(kwargs)

    def get(self):
        return self.value

    def delete(self, *args):
        self.value = ""

    def focus_set(self):
        pass

    title = geometry = minsize = destroy = lambda *args: None


class EditorTests(unittest.TestCase):
    def setUp(self):
        Widget.packed = []
        widgets = {name: Widget for name in (
            "Frame", "Label", "Entry", "Button", "Spinbox", "Canvas", "IntVar"
        )}
        with patch.multiple(editor.tk, **widgets):
            self.root = Widget()
            self.app = editor.PhotoTextEditor(self.root)
        self.app.refresh = Mock()
        self.app.get_font = Mock(return_value=ImageFont.load_default())

    def add(self, text):
        self.app.text_entry.value = text
        return self.app.add_text()

    def test_actions_visible_before_canvas_and_disabled_initially(self):
        self.assertLess(Widget.packed.index(self.app.save_button), Widget.packed.index(self.app.canvas))
        self.assertEqual(self.app.save_button.options["state"], "disabled")
        self.assertEqual(self.app.undo_button.options["state"], "disabled")
        self.assertEqual(self.app.redo_button.options["state"], "disabled")

    def test_redo_restores_order_position_and_style(self):
        self.app.image = Image.new("RGB", (100, 80))
        self.add("2d")
        self.add("5d")
        self.app.texts[-1].set_position(27, 61)
        self.app.texts[-1].font_size = 45
        self.app.texts[-1].color = "#123456"
        original = list(self.app.texts)
        self.app.undo_last_text()
        self.app.undo_last_text()
        self.assertEqual(self.app.redo_button.options["state"], "normal")
        self.app.text_entry.value = "draft"
        self.assertEqual(self.app.text_entry.bindings["<Control-y>"](), "break")
        self.assertEqual(self.app.texts, original[:1])
        self.assertEqual(self.app.redo_last_text(), "break")
        self.assertEqual(self.app.texts, original)
        restored = self.app.texts[-1]
        self.assertEqual((restored.x, restored.y, restored.font_size, restored.color), (27, 61, 45, "#123456"))
        self.assertEqual(self.app.text_entry.value, "draft")
        self.assertEqual(self.app.selected_text, 1)
        self.assertEqual(self.app.redo_button.options["state"], "disabled")
        self.assertEqual(self.app.redo_last_text(), "break")
        self.assertEqual(self.app.texts, original)
        self.assertEqual(self.root.bindings["<Control-y>"], self.app.redo_last_text)

    def test_new_text_clears_redo_but_empty_input_does_not(self):
        self.app.image = Image.new("RGB", (100, 80))
        self.add("2d")
        self.app.undo_last_text()
        self.add("  ")
        self.assertEqual(len(self.app.redo_texts), 1)
        self.add("3d")
        self.assertEqual(self.app.redo_texts, [])
        self.app.redo_last_text()
        self.assertEqual([t.text for t in self.app.texts], ["3打"])

    def test_photo_change_clears_redo_history(self):
        with tempfile.TemporaryDirectory() as folder:
            self.setup_photos(folder)
            self.add("2d")
            self.app.undo_last_text()
            self.app.next_photo()
            self.assertEqual(self.app.redo_texts, [])
            self.assertEqual(self.app.redo_button.options["state"], "disabled")
            self.app.redo_last_text()
            self.assertEqual(self.app.texts, [])

    def test_add_without_image_is_safe(self):
        self.assertEqual(self.add("1d"), "break")
        self.assertEqual(self.app.texts, [])

    def test_enter_adds_and_control_enter_saves_without_adding(self):
        self.app.image = Image.new("RGB", (100, 80))
        self.app.text_entry.value = "2d"
        self.assertEqual(self.app.text_entry.bindings["<Return>"](), "break")
        self.assertEqual(self.app.texts[0].text, "2打")
        self.app.text_entry.value = "not added"
        # Sem arquivos, Ctrl+Enter deve parar o evento sem adicionar o rascunho.
        self.assertEqual(self.app.text_entry.bindings["<Control-Return>"](), "break")
        self.assertEqual(len(self.app.texts), 1)
        self.assertEqual(self.app.text_entry.value, "not added")
        for key in ("<Control-Return>", "<Control-KP_Enter>", "<Control-s>"):
            self.assertEqual(self.root.bindings[key], self.app.save_and_next)

    def test_undo_removes_last_added_even_after_moving(self):
        self.app.image = Image.new("RGB", (100, 80))
        self.add("2d")
        first = self.app.texts[0]
        self.add("5d")
        self.app.texts[-1].move(30, 10)
        self.app.dragging = True
        self.app.text_entry.value = "unfinished"
        self.assertEqual(self.app.text_entry.bindings["<Control-z>"](), "break")
        self.assertEqual(self.app.texts, [first])
        self.assertEqual(self.app.selected_text, 0)
        self.assertFalse(self.app.dragging)
        self.assertEqual(self.app.text_entry.value, "unfinished")
        self.app.undo_last_text()
        self.assertIsNone(self.app.selected_text)
        self.assertEqual(self.app.undo_button.options["state"], "disabled")
        self.assertEqual(self.app.save_button.options["state"], "disabled")
        self.assertEqual(self.app.undo_last_text(), "break")

    def setup_photos(self, folder):
        folder = Path(folder)
        self.app.files = [folder / "a.png", folder / "b.png"]
        for path in self.app.files:
            Image.new("RGB", (100, 80), "white").save(path)
        self.app.output_dir = folder / "editadas"
        self.app.output_dir.mkdir()
        self.app.load_photo()

    def test_save_writes_image_then_advances_and_resets_undo(self):
        with tempfile.TemporaryDirectory() as folder:
            self.setup_photos(folder)
            self.add("2")
            original = self.app.files[0].read_bytes()
            self.assertEqual(self.app.save_and_next(), "break")
            output = self.app.output_dir / "a.png"
            self.assertTrue(output.is_file())
            with Image.open(output) as saved:
                self.assertEqual(saved.size, (100, 80))
                self.assertNotEqual(saved.convert("RGB").tobytes(), Image.new("RGB", (100,80), "white").tobytes())
            self.assertEqual(self.app.files[0].read_bytes(), original)
            self.assertEqual(self.app.index, 1)
            self.assertEqual(self.app.texts, [])
            self.assertEqual(self.app.undo_button.options["state"], "disabled")

    def test_save_failure_keeps_photo_and_annotations(self):
        with tempfile.TemporaryDirectory() as folder:
            self.setup_photos(folder)
            self.add("2")
            with patch.object(Image.Image, "save", side_effect=OSError("disk full")), patch.object(editor.messagebox, "showerror") as error:
                self.assertEqual(self.app.save_and_next(), "break")
                error.assert_called_once()
            self.assertEqual(self.app.index, 0)
            self.assertEqual(len(self.app.texts), 1)

    def test_no_text_does_not_save_or_advance(self):
        with tempfile.TemporaryDirectory() as folder:
            self.setup_photos(folder)
            with patch.object(editor.messagebox, "showwarning") as warning:
                self.app.save_and_next()
                warning.assert_called_once()
            self.assertEqual(self.app.index, 0)
            self.assertFalse(list(self.app.output_dir.iterdir()))

    def test_last_photo_saves_and_reports_completion(self):
        with tempfile.TemporaryDirectory() as folder:
            self.setup_photos(folder)
            self.app.index = 1
            self.app.load_photo()
            self.add("3")
            with patch.object(editor.messagebox, "showinfo") as info:
                self.app.save_and_next()
                info.assert_called_once()
            self.assertTrue((self.app.output_dir / "b.png").is_file())
            self.assertEqual(self.app.index, 1)


if __name__ == "__main__":
    unittest.main()
