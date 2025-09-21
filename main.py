import sys
import os
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QListWidget, QLabel
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt, QTimer
import pygame


class pom_pom_pom(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pom_popom_pom")
        self.setGeometry(100, 100, 1000, 800)

        try:
            pygame.mixer.init()
        except pygame.error as e:
            
            self.mixer_error = str(e)
            
        self.mixer_error = None
        self.channels = {}
        self.sounds = {}
        self.tracks = {}
        self.play_pause_buttons = {}
        self.volumes = {}
        self.current_playing = None
 


        if hasattr(sys, "_MEIPASS"):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))
        self.music_folder = os.path.join(base_path, "music")
        self.image_folder = os.path.join(base_path, "images")
        self.background_image = os.path.join(self.image_folder, "pihu.png")

        self.main_widget = QWidget()
        self.setCentralWidget(self.main_widget)
        self.main_layout = QVBoxLayout(self.main_widget)
        self.setStyleSheet(
            f"""
            QMainWindow {{
                background-image: url({self.background_image});
                background-position: center;
                border: 2px solid #8b5a2b;
            }}
            QLabel {{
                color: #f5f5f5;
                font-family: 'DejaVu Sans';
                font-size: 14px;
                background: transparent;
            }}
            QPushButton {{
                background-color: #2b2c8b;
                color: #f5f5f5;
                font-family: 'DejaVu Sans';
                font-size: 14px;
                border: 1px solid #6b4e31;
                border-radius: 10px;
                padding: 5px;
            }}
            QPushButton:hover {{
                background-color: #d2691e;
            }}
            
            QListWidget {{
                background-color: #3c2f2f;
                color: #f5f5f5;
                font-family: 'DejaVu Sans';
                font-size: 12px;
                border: 1px solid #6b4e31;
            }}
            """
        )

        self.control_widget = QWidget()
        self.control_layout = QVBoxLayout(self.control_widget)
        self.main_layout.addWidget(self.control_widget)


        self.check_timer = QTimer(self)
        self.check_timer.timeout.connect(self.check_playback)
        self.check_timer.start(500)

        self.load_music_folder()

    def load_music_folder(self):
        if self.mixer_error:
            self.now_playing_label.setText(f"Mixer Error: {self.mixer_error}")
            return
        if not os.path.exists(self.music_folder):
            self.now_playing_label.setText("Error: Music folder not found")
            return
        if not os.path.exists(self.background_image):
            self.now_playing_label.setText("Error: Background image not found")

        self.channels.clear()
        self.sounds.clear()
        self.tracks.clear()
        self.play_pause_buttons.clear()
        self.volumes.clear()

        for i in reversed(range(self.control_layout.count())):
            widget = self.control_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        tracks = [f for f in os.listdir(self.music_folder) if f.endswith(".wav")]
        pygame.mixer.set_num_channels(len(tracks))

        for i in range(0, len(tracks), 2):
            pair_layout = QHBoxLayout()
            file = tracks[i]
            track_path = os.path.join(self.music_folder, file)
            track_name = os.path.basename(file)
            self.tracks[track_name] = track_path

            try:
                sound = pygame.mixer.Sound(track_path)
                self.sounds[track_name] = sound

            except pygame.error as e:
                self.now_playing_label.setText(f"Error loading {track_name}: {str(e)}")
                continue

            channel = pygame.mixer.Channel(len(self.channels))
            self.channels[track_name] = channel
            self.volumes[track_name] = 0.5

            track_layout = QHBoxLayout()



            
            track_name_show= track_name.removesuffix(".wav")
            play_pause_button = QPushButton(track_name_show)
            play_pause_button.clicked.connect(lambda _, name=track_name: self.toggle_track(name))
            self.play_pause_buttons[track_name] = play_pause_button
            track_layout.addWidget(play_pause_button)

            

            pair_layout.addLayout(track_layout)

            if i + 1 < len(tracks):
                file = tracks[i + 1]
                track_path = os.path.join(self.music_folder, file)
                track_name = os.path.basename(file)
                self.tracks[track_name] = track_path

                try:
                    sound = pygame.mixer.Sound(track_path)
                    self.sounds[track_name] = sound
                except pygame.error as e:
                    continue

                channel = pygame.mixer.Channel(len(self.channels))
                self.channels[track_name] = channel
                self.volumes[track_name] = 0.5

                track_layout = QHBoxLayout()
              
                track_name_show= track_name.removesuffix(".wav")
                play_pause_button = QPushButton(track_name_show)

                play_pause_button.clicked.connect(lambda _, name=track_name: self.toggle_track(name))
                self.play_pause_buttons[track_name] = play_pause_button
                track_layout.addWidget(play_pause_button)

                

                pair_layout.addLayout(track_layout)

            self.control_layout.addLayout(pair_layout)

    def toggle_track(self, track_name):
        if track_name == self.current_playing:
            self.channels[track_name].stop()
            self.play_pause_buttons[track_name].setText("Play")
            self.current_playing = None
        else:
            if self.current_playing:
                self.channels[self.current_playing].stop()
                self.play_pause_buttons[self.current_playing].setText("Play")
            
            self.channels[track_name].play(self.sounds[track_name], loops=0)
            self.channels[track_name].set_volume(self.volumes[track_name])
            
                

    def check_playback(self):
        if self.current_playing and not self.channels[self.current_playing].get_busy():
            self.play_pause_buttons[self.current_playing].setText("Play")
            self.current_playing = None

    
    def closeEvent(self, event):
        self.check_timer.stop()
        pygame.mixer.quit()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = pom_pom_pom()
    window.show()
    sys.exit(app.exec())