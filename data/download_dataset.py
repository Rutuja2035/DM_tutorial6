import os
import zipfile
import requests
import pandas as pd

MOVIELENS_URL = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "raw")
ZIP_PATH = os.path.join(RAW_DIR, "ml-latest-small.zip")

def download_movielens():
    """Downloads and extracts the MovieLens Small dataset (~100k ratings)."""
    os.makedirs(RAW_DIR, exist_ok=True)
    
    print(f"[*] Downloading MovieLens dataset from {MOVIELENS_URL}...")
    try:
        response = requests.get(MOVIELENS_URL, stream=True, timeout=15)
        if response.status_code == 200:
            with open(ZIP_PATH, 'wb') as f:
                for chunk in response.iter_content(chunk_size=1024*1024):
                    if chunk:
                        f.write(chunk)
            print("[+] Download completed successfully.")
            
            print("[*] Extracting files...")
            with zipfile.ZipFile(ZIP_PATH, 'r') as zip_ref:
                zip_ref.extractall(RAW_DIR)
            print("[+] Extraction complete.")
            return True
        else:
            print(f"[-] Download failed with status code {response.status_code}")
            return False
    except Exception as e:
        print(f"[-] Error downloading MovieLens dataset: {e}")
        return False

def get_dataset_paths():
    """Returns absolute paths to movies.csv and ratings.csv, downloading if missing."""
    movielens_dir = os.path.join(RAW_DIR, "ml-latest-small")
    movies_path = os.path.join(movielens_dir, "movies.csv")
    ratings_path = os.path.join(movielens_dir, "ratings.csv")
    
    if os.path.exists(movies_path) and os.path.exists(ratings_path):
        print("[+] Using existing MovieLens dataset.")
        return movies_path, ratings_path
        
    print("[!] MovieLens raw dataset not found locally.")
    success = download_movielens()
    
    if success and os.path.exists(movies_path) and os.path.exists(ratings_path):
        return movies_path, ratings_path
        
    # Fallback to local seed datasets
    print("[*] Falling back to pre-bundled seed dataset.")
    seed_movies = os.path.join(BASE_DIR, "movies_seed.csv")
    seed_ratings = os.path.join(BASE_DIR, "ratings_seed.csv")
    return seed_movies, seed_ratings

if __name__ == "__main__":
    download_movielens()
