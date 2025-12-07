import sys
import json
import os
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QSpinBox, QFileDialog, QTextEdit,
    QProgressBar, QGroupBox, QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QObject
from PyQt6.QtGui import QFont, QTextCursor, QIcon
import io
import contextlib
import ctypes

# Import functions from app.py
from app import generate_clip_storage, render_video


class OutputRedirector(QObject):
    """Redirect stdout/stderr to QTextEdit"""
    output_written = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.buffer = io.StringIO()
    
    def write(self, text):
        if text.strip():  # Only emit non-empty text
            self.output_written.emit(text)
    
    def flush(self):
        pass


class WorkerThread(QThread):
    """Generic worker thread for long-running operations"""
    progress = pyqtSignal(int)
    finished = pyqtSignal(bool, str)  # success, message
    
    def __init__(self, func, *args, **kwargs):
        super().__init__()
        self.func = func
        self.args = args
        self.kwargs = kwargs
    
    def run(self):
        try:
            # Inject progress callback if the function accepts it
            self.kwargs['progress_callback'] = self.progress.emit
            self.func(*self.args, **self.kwargs)
            self.finished.emit(True, "Operation completed successfully!")
        except Exception as e:
            self.finished.emit(False, f"Error: {str(e)}")


class AudiobookVideoCreatorUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Audiobook Video Creator")
        self.setWindowIcon(QIcon("logo/logo.png"))
        self.setMinimumSize(900, 900)
        
        # Settings file
        self.settings_file = "settings.json"
        self.settings = self.load_settings()
        
        # Worker thread
        self.worker = None
        
        # Setup UI
        self.init_ui()
        self.apply_styles()
        
        # Redirect stdout/stderr
        self.setup_output_redirect()
    
    def load_settings(self):
        """Load settings from JSON file"""
        default_settings = {
            "images_dir": "images",
            "overlays_dir": "overlays",
            "storage_dir": "clip_storage",
            "last_audio_path": "",
            "storage_dir": "clip_storage",
            "last_audio_path": "",
            "last_output_path": "",
            "seg_min": 20,
            "seg_max": 30
        }
        
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r') as f:
                    loaded = json.load(f)
                    default_settings.update(loaded)
            except Exception as e:
                print(f"Error loading settings: {e}")
        
        return default_settings
    
    def save_settings(self):
        """Save settings to JSON file"""
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
        except Exception as e:
            print(f"Error saving settings: {e}")
    
    def init_ui(self):
        """Initialize UI components"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel("🎬 Audiobook Video Creator")
        title.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)
        
        # Directory Selection Section
        dir_group = self.create_directory_section()
        main_layout.addWidget(dir_group)
        
        # Duration Settings Section
        duration_group = self.create_duration_settings_section()
        main_layout.addWidget(duration_group)
        
        # Clip Generation Section
        clip_group = self.create_clip_generation_section()
        main_layout.addWidget(clip_group)
        
        # Video Rendering Section
        render_group = self.create_video_rendering_section()
        main_layout.addWidget(render_group)
        
        # Console Output Section
        console_group = self.create_console_section()
        main_layout.addWidget(console_group)
        
        main_layout.addStretch()
        central_widget.setLayout(main_layout)
    
    def create_directory_section(self):
        """Create directory selection section"""
        group = QGroupBox("📁 Directory Settings")
        layout = QVBoxLayout()
        
        # Images Directory
        images_layout = QHBoxLayout()
        images_label = QLabel("Images:")
        images_label.setMinimumWidth(80)
        self.images_path = QLineEdit(self.settings["images_dir"])
        images_btn = QPushButton("Browse")
        images_btn.clicked.connect(lambda: self.browse_directory("images_dir", self.images_path))
        images_layout.addWidget(images_label)
        images_layout.addWidget(self.images_path)
        images_layout.addWidget(images_btn)
        layout.addLayout(images_layout)
        
        # Overlays Directory
        overlays_layout = QHBoxLayout()
        overlays_label = QLabel("Overlays:")
        overlays_label.setMinimumWidth(80)
        self.overlays_path = QLineEdit(self.settings["overlays_dir"])
        overlays_btn = QPushButton("Browse")
        overlays_btn.clicked.connect(lambda: self.browse_directory("overlays_dir", self.overlays_path))
        overlays_layout.addWidget(overlays_label)
        overlays_layout.addWidget(self.overlays_path)
        overlays_layout.addWidget(overlays_btn)
        layout.addLayout(overlays_layout)
        
        # Storage Directory
        storage_layout = QHBoxLayout()
        storage_label = QLabel("Storage:")
        storage_label.setMinimumWidth(80)
        self.storage_path = QLineEdit(self.settings["storage_dir"])
        storage_btn = QPushButton("Browse")
        storage_btn.clicked.connect(lambda: self.browse_directory("storage_dir", self.storage_path))
        storage_layout.addWidget(storage_label)
        storage_layout.addWidget(self.storage_path)
        storage_layout.addWidget(storage_btn)
        layout.addLayout(storage_layout)
        
        group.setLayout(layout)
        group.setLayout(layout)
        return group
    
    def create_duration_settings_section(self):
        """Create duration settings section"""
        group = QGroupBox("⏱️ Clip Duration Settings")
        layout = QHBoxLayout()
        
        # Min Duration
        min_label = QLabel("Min Duration (s):")
        self.seg_min = QSpinBox()
        self.seg_min.setMinimum(1)
        self.seg_min.setMaximum(3600)
        self.seg_min.setValue(self.settings.get("seg_min", 20))
        self.seg_min.setSuffix(" s")
        layout.addWidget(min_label)
        layout.addWidget(self.seg_min)
        
        # Max Duration
        max_label = QLabel("Max Duration (s):")
        self.seg_max = QSpinBox()
        self.seg_max.setMinimum(1)
        self.seg_max.setMaximum(3600)
        self.seg_max.setValue(self.settings.get("seg_max", 30))
        self.seg_max.setSuffix(" s")
        layout.addWidget(max_label)
        layout.addWidget(self.seg_max)
        
        layout.addStretch()
        group.setLayout(layout)
        return group
    
    def create_clip_generation_section(self):
        """Create clip generation section"""
        group = QGroupBox("🎞️ Generate Clip Storage")
        layout = QVBoxLayout()
        
        # Input row
        input_layout = QHBoxLayout()
        count_label = QLabel("Number of clips:")
        self.clip_count = QSpinBox()
        self.clip_count.setMinimum(1)
        self.clip_count.setMaximum(10000)
        self.clip_count.setValue(30)
        self.clip_count.setSuffix(" clips")
        
        self.generate_btn = QPushButton("🚀 Generate Clips")
        self.generate_btn.clicked.connect(self.generate_clips)
        
        input_layout.addWidget(count_label)
        input_layout.addWidget(self.clip_count)
        input_layout.addStretch()
        input_layout.addWidget(self.generate_btn)
        layout.addLayout(input_layout)
        
        # Progress bar
        self.clip_progress = QProgressBar()
        self.clip_progress.setVisible(False)
        layout.addWidget(self.clip_progress)
        
        # Status label
        self.clip_status = QLabel("")
        self.clip_status.setWordWrap(True)
        layout.addWidget(self.clip_status)
        
        group.setLayout(layout)
        return group
    
    def create_video_rendering_section(self):
        """Create video rendering section"""
        group = QGroupBox("🎥 Render Video from MP3")
        layout = QVBoxLayout()
        
        # Audio file selection
        audio_layout = QHBoxLayout()
        audio_label = QLabel("Audio File:")
        audio_label.setMinimumWidth(80)
        self.audio_path = QLineEdit(self.settings.get("last_audio_path", ""))
        audio_btn = QPushButton("Browse MP3")
        audio_btn.clicked.connect(self.browse_audio_file)
        audio_layout.addWidget(audio_label)
        audio_layout.addWidget(self.audio_path)
        audio_layout.addWidget(audio_btn)
        layout.addLayout(audio_layout)
        
        # Output file selection
        output_layout = QHBoxLayout()
        output_label = QLabel("Output:")
        output_label.setMinimumWidth(80)
        self.output_path = QLineEdit(self.settings.get("last_output_path", ""))
        output_btn = QPushButton("Browse")
        output_btn.clicked.connect(self.browse_output_file)
        output_layout.addWidget(output_label)
        output_layout.addWidget(self.output_path)
        output_layout.addWidget(output_btn)
        layout.addLayout(output_layout)
        
        # Render button
        self.render_btn = QPushButton("🎬 Render Video")
        self.render_btn.clicked.connect(self.render_video_ui)
        layout.addWidget(self.render_btn)
        
        # Progress bar
        self.render_progress = QProgressBar()
        self.render_progress.setVisible(False)
        layout.addWidget(self.render_progress)
        
        # Status label
        self.render_status = QLabel("")
        self.render_status.setWordWrap(True)
        layout.addWidget(self.render_status)
        
        group.setLayout(layout)
        return group
    
    def create_console_section(self):
        """Create console output section"""
        group = QGroupBox("📋 Console Output")
        layout = QVBoxLayout()
        
        self.console = QTextEdit()
        self.console.setReadOnly(True)
        self.console.setMaximumHeight(200)
        self.console.setFont(QFont("Consolas", 9))
        layout.addWidget(self.console)
        
        # Clear button
        clear_btn = QPushButton("Clear Console")
        clear_btn.clicked.connect(self.console.clear)
        layout.addWidget(clear_btn)
        
        group.setLayout(layout)
        return group
    
    def setup_output_redirect(self):
        """Setup stdout/stderr redirection to console"""
        self.output_redirector = OutputRedirector()
        self.output_redirector.output_written.connect(self.append_console)
        
        # Redirect stdout and stderr
        sys.stdout = self.output_redirector
        sys.stderr = self.output_redirector
    
    def append_console(self, text):
        """Append text to console"""
        self.console.append(text.rstrip())
        self.console.moveCursor(QTextCursor.MoveOperation.End)
    
    def browse_directory(self, setting_key, line_edit):
        """Browse for directory"""
        current_path = line_edit.text() or "."
        directory = QFileDialog.getExistingDirectory(
            self, "Select Directory", current_path
        )
        if directory:
            line_edit.setText(directory)
            self.settings[setting_key] = directory
            self.save_settings()
    
    def browse_audio_file(self):
        """Browse for audio file"""
        current_path = self.audio_path.text() or "."
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Audio File", current_path,
            "Audio Files (*.mp3 *.wav *.m4a);;All Files (*.*)"
        )
        if file_path:
            self.audio_path.setText(file_path)
            # self.settings["last_audio_path"] = file_path
            
            # Auto-generate output path
            audio_file = Path(file_path)
            output_file = audio_file.parent / f"video_stock_{audio_file.stem}.mp4"
            self.output_path.setText(str(output_file))
            # self.settings["last_output_path"] = str(output_file)
            
            self.save_settings()
    
    def browse_output_file(self):
        """Browse for output file"""
        current_path = self.output_path.text() or "."
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Video As", current_path,
            "Video Files (*.mp4);;All Files (*.*)"
        )
        if file_path:
            # Ensure .mp4 extension
            if not file_path.endswith('.mp4'):
                file_path += '.mp4'
            self.output_path.setText(file_path)
            self.settings["last_output_path"] = file_path
            self.save_settings()
    
    def generate_clips(self):
        """Generate clips in background thread"""
        if self.worker and self.worker.isRunning():
            QMessageBox.warning(self, "Busy", "An operation is already running!")
            return
        
        # Update settings from UI
        self.settings["images_dir"] = self.images_path.text()
        self.settings["overlays_dir"] = self.overlays_path.text()
        self.settings["storage_dir"] = self.storage_path.text()
        self.settings["seg_min"] = self.seg_min.value()
        self.settings["seg_max"] = self.seg_max.value()
        self.save_settings()
        
        # Validate directories
        if not os.path.exists(self.settings["images_dir"]):
            QMessageBox.critical(self, "Error", f"Images directory not found: {self.settings['images_dir']}")
            return
        
        count = self.clip_count.value()
        
        # Show progress
        self.clip_progress.setVisible(True)
        self.clip_progress.setRange(0, 100)
        self.clip_progress.setValue(0)
        self.clip_progress.setTextVisible(True)
        self.clip_status.setText(f"Generating {count} clips...")
        self.generate_btn.setEnabled(False)
        
        # Start worker thread
        self.worker = WorkerThread(
            generate_clip_storage,
            count=count,
            storage_dir=self.settings["storage_dir"],
            images_dir=self.settings["images_dir"],
            overlays_dir=self.settings["overlays_dir"],
            width=1280,
            height=720,
            fps=24,
            seg_min=self.settings["seg_min"],
            seg_max=self.settings["seg_max"],
            seed=0,
            max_workers=2
        )
        self.worker.progress.connect(self.update_clip_progress)
        self.worker.finished.connect(self.on_clip_generation_finished)
        self.worker.start()
        
    def update_clip_progress(self, value):
        """Update clip generation progress"""
        self.clip_progress.setValue(value)
        self.clip_status.setText(f"Generating clips... {value}%")
    
    def on_clip_generation_finished(self, success, message):
        """Handle clip generation completion"""
        self.clip_progress.setVisible(False)
        self.generate_btn.setEnabled(True)
        
        if success:
            self.clip_status.setText(f"✅ {message}")
            QMessageBox.information(self, "Success", message)
        else:
            self.clip_status.setText(f"❌ {message}")
            QMessageBox.critical(self, "Error", message)
    
    def render_video_ui(self):
        """Render video in background thread"""
        if self.worker and self.worker.isRunning():
            QMessageBox.warning(self, "Busy", "An operation is already running!")
            return
        
        # Update settings from UI
        self.settings["images_dir"] = self.images_path.text()
        self.settings["overlays_dir"] = self.overlays_path.text()
        self.settings["storage_dir"] = self.storage_path.text()
        self.settings["storage_dir"] = self.storage_path.text()
        self.settings["seg_min"] = self.seg_min.value()
        self.settings["seg_max"] = self.seg_max.value()
        self.save_settings()
        
        # Validate inputs
        audio_path = self.audio_path.text()
        output_path = self.output_path.text()
        
        if not audio_path or not os.path.exists(audio_path):
            QMessageBox.critical(self, "Error", "Please select a valid audio file!")
            return
        
        if not output_path:
            QMessageBox.critical(self, "Error", "Please specify an output path!")
            return
        
        if not os.path.exists(self.settings["images_dir"]):
            QMessageBox.critical(self, "Error", f"Images directory not found: {self.settings['images_dir']}")
            return
        
        # Show progress
        self.render_progress.setVisible(True)
        self.render_progress.setRange(0, 100)
        self.render_progress.setValue(0)
        self.render_progress.setTextVisible(True)
        self.render_status.setText("Rendering video...")
        self.render_btn.setEnabled(False)
        
        # Start worker thread
        self.worker = WorkerThread(
            render_video,
            audio_path=audio_path,
            images_dir=self.settings["images_dir"],
            overlays_dir=self.settings["overlays_dir"],
            out_path=output_path,
            seed=0,
            width=1280,
            height=720,
            fps=24,
            seg_min=self.settings["seg_min"],
            seg_max=self.settings["seg_max"],
            crossfade=1.5
        )
        self.worker.progress.connect(self.update_render_progress)
        self.worker.finished.connect(self.on_render_finished)
        self.worker.start()
        
    def update_render_progress(self, value):
        """Update render progress"""
        self.render_progress.setValue(value)
        self.render_status.setText(f"Rendering video... {value}%")
    
    def on_render_finished(self, success, message):
        """Handle video rendering completion"""
        self.render_progress.setVisible(False)
        self.render_btn.setEnabled(True)
        
        if success:
            self.render_status.setText(f"✅ {message}")
            QMessageBox.information(self, "Success", f"Video rendered successfully!\n\nOutput: {self.output_path.text()}")
        else:
            self.render_status.setText(f"❌ {message}")
            QMessageBox.critical(self, "Error", message)
    
    def apply_styles(self):
        """Apply modern dark theme styles"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e2e;
            }
            
            QWidget {
                background-color: #1e1e2e;
                color: #cdd6f4;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 10pt;
            }
            
            QLabel {
                color: #cdd6f4;
                padding: 2px;
            }
            
            QGroupBox {
                background-color: #313244;
                border: 2px solid #45475a;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 15px;
                font-weight: bold;
                font-size: 11pt;
            }
            
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 5px 10px;
                color: #89b4fa;
            }
            
            QLineEdit {
                background-color: #45475a;
                border: 2px solid #585b70;
                border-radius: 5px;
                padding: 6px;
                color: #cdd6f4;
                selection-background-color: #89b4fa;
            }
            
            QLineEdit:focus {
                border: 2px solid #89b4fa;
            }
            
            QPushButton {
                background-color: #89b4fa;
                color: #1e1e2e;
                border: none;
                border-radius: 5px;
                padding: 8px 16px;
                font-weight: bold;
                min-width: 80px;
            }
            
            QPushButton:hover {
                background-color: #a6c9ff;
            }
            
            QPushButton:pressed {
                background-color: #6c9bd9;
            }
            
            QPushButton:disabled {
                background-color: #585b70;
                color: #9399b2;
            }
            
            QSpinBox {
                background-color: #45475a;
                border: 2px solid #585b70;
                border-radius: 5px;
                padding: 6px;
                color: #cdd6f4;
                min-width: 120px;
            }
            
            QSpinBox:focus {
                border: 2px solid #89b4fa;
            }
            
            QSpinBox::up-button, QSpinBox::down-button {
                background-color: #585b70;
                border-radius: 3px;
            }
            
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background-color: #6c7086;
            }
            
            QTextEdit {
                background-color: #181825;
                border: 2px solid #45475a;
                border-radius: 5px;
                padding: 8px;
                color: #a6e3a1;
                font-family: 'Consolas', 'Courier New', monospace;
            }
            
            QProgressBar {
                background-color: #45475a;
                border: 2px solid #585b70;
                border-radius: 5px;
                text-align: center;
                height: 25px;
            }
            
            QProgressBar::chunk {
                background-color: #89b4fa;
                border-radius: 3px;
            }
            
            QMessageBox {
                background-color: #1e1e2e;
            }
            
            QMessageBox QLabel {
                color: #cdd6f4;
            }
            
            QMessageBox QPushButton {
                min-width: 60px;
            }
        """)
    
    def closeEvent(self, event):
        """Handle window close event"""
        # Stop worker thread if running
        if self.worker and self.worker.isRunning():
            reply = QMessageBox.question(
                self, "Confirm Exit",
                "An operation is still running. Are you sure you want to exit?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                event.ignore()
                return
            self.worker.terminate()
            self.worker.wait()
        
        # Restore stdout/stderr
        sys.stdout = sys.__stdout__
        sys.stderr = sys.__stderr__
        
        event.accept()


def main():
    # Set AppUserModelID for Windows taskbar icon
    try:
        myappid = 'mycompany.myproduct.subproduct.version' # arbitrary string
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
    except ImportError:
        pass

    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Modern style
    
    window = AudiobookVideoCreatorUI()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
