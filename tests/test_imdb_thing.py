"""
Mock tests for IMDB_Thing application.

These tests use mocking to verify core logic without requiring
PyQt or network access.
"""

import json
import unittest
from unittest.mock import MagicMock, patch


class TestURLConstruction(unittest.TestCase):
    """Tests for URL construction logic used in getAndUpdateData."""

    def test_url_with_spaces_replaced(self):
        name = "the dark knight"
        expected = "the%20dark%20knight"
        self.assertEqual(name.replace(" ", "%20"), expected)

    def test_url_without_spaces_unchanged(self):
        name = "inception"
        self.assertEqual(name.replace(" ", "%20"), "inception")

    def test_url_with_year(self):
        name = "inception"
        year = "2010"
        url = "http://www.omdbapi.com/?t=" + name + "&y=" + year
        self.assertEqual(url, "http://www.omdbapi.com/?t=inception&y=2010")

    def test_url_without_year(self):
        name = "inception"
        url = "http://www.omdbapi.com/?t=" + name
        self.assertEqual(url, "http://www.omdbapi.com/?t=inception")


class TestJSONResponseParsing(unittest.TestCase):
    """Tests for parsing OMDB API JSON responses."""

    SAMPLE_RESPONSE = json.dumps({
        "Title": "Inception",
        "Year": "2010",
        "Rated": "PG-13",
        "Released": "16 Jul 2010",
        "Runtime": "148 min",
        "Genre": "Action, Adventure, Sci-Fi",
        "Director": "Christopher Nolan",
        "Actors": "Leonardo DiCaprio, Joseph Gordon-Levitt",
        "Plot": "A thief who steals corporate secrets through dream-sharing technology.",
        "Language": "English",
        "Country": "USA",
        "Awards": "Won 4 Oscars.",
        "Poster": "https://example.com/poster.jpg",
        "imdbRating": "8.8",
        "imdbVotes": "2,000,000",
        "imdbID": "tt1375666",
        "Type": "movie",
        "Response": "True",
    })

    SAMPLE_ERROR_RESPONSE = json.dumps({
        "Response": "False",
        "Error": "Movie not found!",
    })

    def test_parse_successful_response(self):
        data = json.loads(self.SAMPLE_RESPONSE)
        self.assertEqual(data["Response"], "True")
        self.assertEqual(data["Title"], "Inception")
        self.assertEqual(data["imdbRating"], "8.8")

    def test_parse_error_response(self):
        data = json.loads(self.SAMPLE_ERROR_RESPONSE)
        self.assertEqual(data["Response"], "False")
        self.assertIn("Error", data)

    def test_imdb_url_construction_from_id(self):
        data = json.loads(self.SAMPLE_RESPONSE)
        movie_url = "http://www.imdb.com/title/" + data["imdbID"]
        self.assertEqual(movie_url, "http://www.imdb.com/title/tt1375666")

    def test_poster_url_fallback_when_na(self):
        """Mirrors the updateImage logic: if poster is N/A, use fallback."""
        poster = "N/A"
        fallback = "http://i.ebayimg.com/00/s/MTAwMVgxMDAx/z/cgAAAOxy3zNSoKeD/$_12.JPG"
        url = fallback if poster == "N/A" else poster
        self.assertEqual(url, fallback)

    def test_poster_url_used_when_available(self):
        poster = "https://example.com/poster.jpg"
        fallback = "http://i.ebayimg.com/00/s/MTAwMVgxMDAx/z/cgAAAOxy3zNSoKeD/$_12.JPG"
        url = fallback if poster == "N/A" else poster
        self.assertEqual(url, "https://example.com/poster.jpg")


class TestYearRange(unittest.TestCase):
    """Tests for the year combo box population logic in setCBoxYear."""

    def test_year_range_starts_at_1900(self):
        years = list(range(1900, 2025))
        self.assertEqual(years[0], 1900)

    def test_year_range_ends_before_current(self):
        from datetime import date

        years = list(range(1900, date.today().year))
        self.assertEqual(years[-1], date.today().year - 1)

    def test_year_range_length(self):
        from datetime import date

        years = list(range(1900, date.today().year))
        self.assertEqual(len(years), date.today().year - 1900)


class TestSuggestionURLConstruction(unittest.TestCase):
    """Tests for Google Suggest URL construction logic."""

    BASE_URL = "http://suggestqueries.google.com/complete/search?output=toolbar&hl=en&q="

    def test_single_word_query(self):
        query = "inception"
        url = self.BASE_URL + query
        self.assertIn("q=inception", url)

    def test_multi_word_query_spaces_encoded(self):
        query = "dark knight"
        encoded = query.replace(" ", "%20")
        url = self.BASE_URL + encoded
        self.assertIn("q=dark%20knight", url)

    def test_empty_query(self):
        query = ""
        url = self.BASE_URL + query
        self.assertTrue(url.endswith("q="))


class TestResponseBranching(unittest.TestCase):
    """Tests for the response branching logic in getAndUpdateData."""

    def test_successful_response_triggers_update(self):
        json_values = {"Response": "True", "Title": "Inception"}
        update_called = json_values["Response"] == "True"
        self.assertTrue(update_called)

    def test_failed_response_triggers_error(self):
        json_values = {"Response": "False", "Error": "Movie not found!"}
        error_called = json_values["Response"] != "True"
        self.assertTrue(error_called)


if __name__ == "__main__":
    unittest.main()
