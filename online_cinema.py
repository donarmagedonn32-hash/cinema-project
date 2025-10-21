from __future__ import annotations
import json
import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Dict, Optional, Any
import xml.etree.ElementTree as ET
import os  # Для проверки наличия файла

# ОБЪЯВЛЕНИЕ ИСКЛЮЧЕНИЙ
class CinemaError(Exception):
    pass

class NotFoundError(CinemaError):
    pass

class ValidationError(CinemaError):
    pass

class SerializationError(CinemaError):
    pass

# ОСНОВНЫЕ КЛАССЫ
@dataclass
class Person:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""

@dataclass
class Actor(Person):
    pass

@dataclass
class Director(Person):
    pass

@dataclass
class Genre:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""

@dataclass
class Movie:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    title: str = ""
    year: int = 0
    duration_minutes: int = 0
    genres: List[str] = field(default_factory=list)
    actors: List[str] = field(default_factory=list)
    director: Optional[str] = None
    rating: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> Movie:
        try:
            return Movie(**data)
        except TypeError as e:
            raise SerializationError(f"Ошибка: {e}")

@dataclass
class Profile:
    display_name: str = ""
    avatar_url: Optional[str] = None
    language: str = "en"

@dataclass
class User(Person):
    email: str = ""
    profile: Profile = field(default_factory=Profile)
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

# ОСНОВНАЯ БАЗА ДАННЫХ
class CinemaDB:
    def __init__(self) -> None:
        self.users: Dict[str, User] = {}
        self.movies: Dict[str, Movie] = {}
        self.genres: Dict[str, Genre] = {}
        self.actors: Dict[str, Actor] = {}
        self.directors: Dict[str, Director] = {}

    def create_user(self, user: User) -> None:
        if user.id in self.users:
            raise ValidationError("User already exists")
        self.users[user.id] = user

    def create_movie(self, movie: Movie) -> None:
        if movie.id in self.movies:
            raise ValidationError("Movie already exists")
        self.movies[movie.id] = movie

    def to_json(self) -> str:
        data = {
            "users": [asdict(u) for u in self.users.values()],
            "genres": [asdict(g) for g in self.genres.values()],
            "actors": [asdict(a) for a in self.actors.values()],
            "directors": [asdict(d) for d in self.directors.values()],
            "movies": [asdict(m) for m in self.movies.values()],
        }
        return json.dumps(data, ensure_ascii=False, indent=2)

    def save_to_file(self, filename: str) -> None:
        """Сохраняет базу данных в JSON-файл"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(self.to_json())

    def load_from_file(self, filename: str) -> None:
        """Загружает данные из JSON-файла"""
        if not os.path.exists(filename):
            print(f"Файл {filename} не найден.")
            return

        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Восстанавливаю объекты из данных
        for g in data.get('genres', []):
            genre = Genre(**g)
            self.genres[genre.id] = genre

        for a in data.get('actors', []):
            actor = Actor(**a)
            self.actors[actor.id] = actor

        for d in data.get('directors', []):
            director = Director(**d)
            self.directors[director.id] = director

        for m in data.get('movies', []):
            movie = Movie.from_dict(m)
            self.movies[movie.id] = movie

        for u in data.get('users', []):
            profile_data = u.get('profile', {})
            profile = Profile(**profile_data)
            user = User(id=u['id'], name=u['name'], email=u['email'], profile=profile, created_at=u['created_at'])
            self.users[user.id] = user

# ФУНКЦИЯ ДЛЯ XML
def save_to_xml(db: CinemaDB, filename: str) -> None:
    import xml.etree.ElementTree as ET

    root = ET.Element("CinemaDB")

    # Жанры
    genres_el = ET.SubElement(root, "Genres")
    for genre in db.genres.values():
        g_el = ET.SubElement(genres_el, "Genre", id=genre.id)
        ET.SubElement(g_el, "Name").text = genre.name

    # Актёры
    actors_el = ET.SubElement(root, "Actors")
    for actor in db.actors.values():
        a_el = ET.SubElement(actors_el, "Actor", id=actor.id)
        ET.SubElement(a_el, "Name").text = actor.name

    # Режиссёры
    directors_el = ET.SubElement(root, "Directors")
    for director in db.directors.values():
        d_el = ET.SubElement(directors_el, "Director", id=director.id)
        ET.SubElement(d_el, "Name").text = director.name

    # Фильмы
    movies_el = ET.SubElement(root, "Movies")
    for movie in db.movies.values():
        m_el = ET.SubElement(movies_el, "Movie", id=movie.id)
        ET.SubElement(m_el, "Title").text = movie.title
        ET.SubElement(m_el, "Year").text = str(movie.year)
        ET.SubElement(m_el, "Duration").text = str(movie.duration_minutes)
        ET.SubElement(m_el, "Rating").text = str(movie.rating)

        genres_sub = ET.SubElement(m_el, "Genres")
        for g_id in movie.genres:
            ET.SubElement(genres_sub, "GenreID").text = g_id

        actors_sub = ET.SubElement(m_el, "Actors")
        for a_id in movie.actors:
            ET.SubElement(actors_sub, "ActorID").text = a_id

        if movie.director:
            ET.SubElement(m_el, "DirectorID").text = movie.director

    # Пользователи
    users_el = ET.SubElement(root, "Users")
    for user in db.users.values():
        u_el = ET.SubElement(users_el, "User", id=user.id)
        ET.SubElement(u_el, "Name").text = user.name
        ET.SubElement(u_el, "Email").text = user.email
        ET.SubElement(u_el, "CreatedAt").text = user.created_at

        profile_el = ET.SubElement(u_el, "Profile")
        ET.SubElement(profile_el, "DisplayName").text = user.profile.display_name
        ET.SubElement(profile_el, "AvatarURL").text = str(user.profile.avatar_url) if user.profile.avatar_url else ""
        ET.SubElement(profile_el, "Language").text = user.profile.language

    tree = ET.ElementTree(root)
    tree.write(filename, encoding="utf-8", xml_declaration=True)

# РАБОТA ПРОГРАММЫ
if __name__ == "__main__":
    db = CinemaDB()

    db.load_from_file('cinema_data.json')

    
    # Жанры
    g1 = Genre(name="Action")
    g2 = Genre(name="Sci-Fi")
    g3 = Genre(name="Fantastic")
    db.genres[g1.id] = g1
    db.genres[g2.id] = g2
    db.genres[g2.id] = g3

    # Актёры
    a1 = Actor(name="Keanu Reeves")
    a2 = Actor(name="Carrie-Anne Moss")
    a3 = Actor(name="Mattew Makkonahi")
    db.actors[a1.id] = a1
    db.actors[a2.id] = a2
    db.actors[a3.id] = a3


    # Режиссёры
    d1 = Director(name="Lana Wachowski")
    d3 = Director(name="Christopher Nolan")
    db.directors[d1.id] = d1
    db.directors[d3.id] = d3


    # Фильмы
    movie1 = Movie(
        title="The Matrix",
        year=1999,
        duration_minutes=136,
        genres=[g1.id, g2.id],
        actors=[a1.id, a2.id],
        director=d1.id,
        rating=8.7,
    )
    db.create_movie(movie1)

    movie2 = Movie(
        title="John Wick",
        year=2014,
        duration_minutes=101,
        genres=[g1.id],
        actors=[a1.id],
        director=None,
        rating=7.4,
    )
    db.create_movie(movie2)

    movie3 = Movie(
        title="Interstellar",
        year=2014,
        duration_minutes=169,
        genres=[g3.id],
        actors=[a3.id],
        director=d3.id,
        rating=9.8,
    )
            
    db.create_movie(movie3)

    # Пользователи
    user1 = User(name="Timofey Malcev", email="tima10081948som@yandex.ru", profile=Profile(display_name="cloudyxxx"))
    user2 = User(name="Filatov Pavel", email="filatov228@gmail.com", profile=Profile(display_name="jigginy"))
    db.create_user(user1)
    db.create_user(user2)

    db.save_to_file('cinema_data.json')
    save_to_xml(db, 'cinema_data.xml')

    print(db.to_json())
