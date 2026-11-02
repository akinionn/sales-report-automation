from main import FileManager
import pytest

def test_file_manager(tmp_path):
    file_manager = FileManager(tmp_path)

    assert file_manager.get_csv_files() == []
    assert file_manager.count_files() == 0

def test_file_manager_csv(tmp_path):

    january = tmp_path / "january.csv"
    february = tmp_path / "february.csv"
    notes = tmp_path / "notes.txt"

    january.write_text("id,amount\n1,100")
    february.write_text("id,amount\n1,200")
    notes.write_text("notes")

    file_manager = FileManager(tmp_path)

    assert file_manager.count_files() == 2

def test_file_manager_empty_directory(tmp_path):
    nonexistent_folder = tmp_path / "nonexistent"

    file_manager = FileManager(nonexistent_folder)

    with pytest.raises(FileNotFoundError):
        file_manager.get_csv_files()

def test_file_manager_path(tmp_path):
    file = tmp_path / "data.txt"
    file.touch()
    file_manager = FileManager(file)

    with pytest.raises(NotADirectoryError):
        file_manager.get_csv_files()