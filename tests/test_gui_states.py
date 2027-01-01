"""Regresión visual de selecciones. En entorno sin pantalla se omite."""
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock
from PIL import Image
try:
    import tkinter as tk
except ImportError:
    raise unittest.SkipTest('Prueba gráfica requiere Tkinter')
from iconos import gui
from iconos.core import convert_file
from iconos.gui import IconosApp

class GuiStateTests(unittest.TestCase):
    def test_preview_survives_combobox_changes(self):
        try:
            app = IconosApp()
        except tk.TclError:
            self.skipTest('Prueba gráfica requiere pantalla')
        try:
            with tempfile.TemporaryDirectory() as d:
                src = Path(d) / 'control.png'
                Image.new('RGBA', (64,64), (40,130,190,128)).save(src)
                app.sources.append(src)
                app.listbox.insert('end',src.name)
                app.listbox.selection_set(0)
                app._on_select()
                app.update()
                self.assertIsNotNone(app.preview)
                app.filter_combo.focus_set()
                for val in ('Automático','Lanczos','Bicubic','Automático'):
                    app.filter_combo.set(val)
                    app._on_filter_mode_change()
                    app.update()
                    self.assertEqual(app.listbox.curselection(),(0,))
                    self.assertIsNotNone(app.preview)
                    self.assertEqual(len(app.preview_canvas.find_all()),1)
                for val in ('Centrar','Recortar','Estirar'):
                    app.mode_combo.set(val)
                    app.update()
                    self.assertIsNotNone(app.preview)
        finally:
            app.destroy()

    def _convert(self, folder, fake_convert):
        """Convierte dos imágenes con un motor simulado; devuelve si sigue trabajando, el estado del botón y los avisos."""
        try:
            app = IconosApp()
        except tk.TclError:
            self.skipTest('Prueba gráfica requiere pantalla')
        try:
            return self._run_batch(app, folder, fake_convert)
        finally:
            # Tkinter usa la primera ventana como raíz: cerrar antes de abrir otra.
            app.destroy()

    def _run_batch(self, app, folder, fake_convert):
        for name in ('uno.png', 'dos.png'):
            src = Path(folder) / name
            Image.new('RGBA', (64, 64), (40, 130, 190, 128)).save(src)
            app.sources.append(src)
            app.listbox.insert('end', name)
        app._update_name_state()
        app.output.set(folder)
        with mock.patch.object(gui, 'convert_file', fake_convert), \
                mock.patch.object(gui, 'messagebox') as box:
            app._start()
            limit = time.monotonic() + 15
            while app.working and time.monotonic() < limit:
                app.update()
                time.sleep(0.01)
        return app.working, app.go.state(), box

    def test_button_recovers_after_unexpected_errors(self):
        for error in (MemoryError(), RuntimeError('fallo'), SyntaxError('broken PNG file')):
            with self.subTest(error=type(error).__name__), tempfile.TemporaryDirectory() as d:
                def fake(source, destination, options):
                    if source.name == 'uno.png':
                        raise error
                    return convert_file(source, destination, options)
                working, state, box = self._convert(d, fake)
                self.assertFalse(working)
                self.assertNotIn('disabled', state)
                box.showwarning.assert_called_once()
                self.assertTrue((Path(d) / 'dos.ico').is_file())

    def test_name_taken_during_conversion_uses_next_suffix(self):
        with tempfile.TemporaryDirectory() as d:
            def fake(source, destination, options):
                if destination.name in ('uno.ico', 'uno_1.ico'):
                    destination.write_bytes(b'ajeno')
                return convert_file(source, destination, options)
            _, _, box = self._convert(d, fake)
            box.showinfo.assert_called_once()
            self.assertEqual((Path(d) / 'uno.ico').read_bytes(), b'ajeno')
            self.assertEqual((Path(d) / 'uno_1.ico').read_bytes(), b'ajeno')
            self.assertTrue((Path(d) / 'uno_2.ico').is_file())
