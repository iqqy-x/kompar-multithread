import requests
import pandas as pd
import time
from tqdm import tqdm
import os
from dotenv import load_dotenv  

load_dotenv()
API_KEY = os.getenv("API_KEY")
URL = "http://api.weatherapi.com/v1/current.json"

def main():
    start_time = time.time()

    df = pd.read_csv("jabarclean.csv")
    df_sample = df  

    results = []

    for i, row in tqdm(df_sample.iterrows(), total=len(df_sample),
                       desc="Mengambil data cuaca (NO THREADS)", ncols=100):
        kabupaten = row["nama_kota"]
        kecamatan = row["nama_kecamatan"]
        lat = row["latitude"]
        lon = row["longitude"]

        try:
            params = {"key": API_KEY, "q": f"{lat},{lon}", "aqi": "no"}
            r = requests.get(URL, params=params, timeout=10)
            js = r.json()

            if "current" in js:
                c = js["current"]
                results.append([
                    kabupaten, kecamatan, lat, lon,
                    c["last_updated"], c["temp_c"], c["humidity"], c["condition"]["text"],
                    c["wind_kph"]/3.6, c["wind_degree"], c["uv"]
                ])
                print(f"[{i}] {kabupaten} - {kecamatan} → {c['temp_c']}°C, {c['condition']['text']}")
            else:
                results.append([kabupaten, kecamatan, lat, lon,
                                "No Data", None, None, None, None, None, None])
                print(f"[{i}] {kabupaten} - {kecamatan} → No Data")

        except Exception as e:
            results.append([kabupaten, kecamatan, lat, lon,
                            f"Error: {str(e)}", None, None, None, None, None, None])
            print(f"[{i}] {kabupaten} - {kecamatan} → Error: {e}")

    columns = ["Kabupaten/Kota", "Kecamatan", "Latitude", "Longitude", "Last Update",
               "Suhu (°C)", "Kelembapan (%)", "Kondisi Cuaca",
               "Kecepatan Angin (m/s)", "Arah Angin (°)", "UV Index"]

    df_out = pd.DataFrame(results, columns=columns)
    df_out.to_excel("no_threads_sore.xlsx", index=False)

    elapsed_time = time.time() - start_time
    menit, detik = divmod(int(elapsed_time), 60)

    print(f"\nHasil disimpan di no_threads_sore.xlsx")
    print(f"Total waktu eksekusi: {menit} menit {detik} detik")

if __name__ == "__main__":
    main()
