# main.py
import sys, requests
from PyQt6.QtWidgets import *
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtCore import Qt
from tmdb import get_daily_movies
from telegram_bot import publish_movie

class MovieApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎬 Movie Publisher")
        self.setMinimumSize(1000, 600)

        self.layout = QGridLayout(self)
        self.movies = get_daily_movies()

        self.load_movies()

    def load_movies(self):
        row = col = 0
        for movie in self.movies:
            if not movie.get("poster_path"):
                continue
            
            btn = QPushButton()
            pix = QPixmap()
            img = requests.get(
                "https://image.tmdb.org/t/p/w300" + movie["poster_path"]
            ).content
            pix.loadFromData(img)

            btn.setIcon(QIcon(pix))
            btn.setIconSize(pix.size())
            btn.clicked.connect(lambda _, m=movie: self.show_details(m))

            self.layout.addWidget(btn, row, col)
            col += 1
            if col == 5:
                col = 0
                row += 1

    def show_details(self, movie):
        dlg = QMessageBox(self)
        dlg.setWindowTitle(movie["title"])
        dlg.setText(
            f"""
🎬 {movie['title']}
⭐ {movie['vote_average']}/10

📝 {movie['overview']}
"""
        )
        dlg.setStandardButtons(QMessageBox.StandardButton.Ok |
                               QMessageBox.StandardButton.Yes)
        dlg.button(QMessageBox.StandardButton.Yes).setText("📤 نشر في القناة")

        if dlg.exec() == QMessageBox.StandardButton.Yes:
            publish_movie(movie)

app = QApplication(sys.argv)
win = MovieApp()
win.show()
sys.exit(app.exec())
