import os
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for
import matplotlib
matplotlib.use('Agg')  # biar jalan di server tanpa GUI
import matplotlib.pyplot as plt
from openai import OpenAI

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads"


# Home (Upload Page + Analisis Text)
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        # Jika input teks analisis ada
        analysis_text = request.form.get("analysis_text")
        if analysis_text and analysis_text.strip():
            # langsung redirect ke analisis teks
            return redirect(url_for("analyze_text", text=analysis_text))

        # Jika upload file
        file = request.files.get("file")
        if file and file.filename != "":
            filename = file.filename
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(filepath)

            # Jika CSV → redirect ke visualisasi
            if filename.endswith(".csv"):
                return redirect(url_for("dashboard", filename=filename, mode="csv"))
            # Jika TXT → redirect ke analisis teks
            elif filename.endswith(".txt"):
                return redirect(url_for("dashboard", filename=filename, mode="txt"))

    return render_template("index.html")


# Dashboard: Visualisasi / Analisis
@app.route("/dashboard/<mode>/<filename>")
def dashboard(mode, filename):
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)

    if mode == "csv":
        df = pd.read_csv(filepath)

        # Buat grafik Inflasi & Suku bunga
        plt.figure()
        df[["Inflasi", "Suku_Bunga"]].plot()
        plt.title("Tren Inflasi & Suku Bunga")
        plt.ylabel("%")
        img1 = f"static/plot1_{filename}.png"
        plt.savefig(img1, bbox_inches="tight")

        # Grafik Cadangan Devisa & Transaksi
        plt.figure()
        df[["Cadangan_Devisa", "Transaksi"]].plot(kind="bar")
        plt.title("Cadangan Devisa & Transaksi")
        img2 = f"static/plot2_{filename}.png"
        plt.savefig(img2, bbox_inches="tight")

        return render_template("dashboard.html", mode="csv", img1=img1, img2=img2)

    elif mode == "txt":
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()

        # Kirim ke GPT
        summary = analyze_with_gpt(text)

        return render_template("dashboard.html", mode="txt", summary=summary, report=text)

    return "Mode tidak dikenali"


# Analisis dari Textbox langsung
@app.route("/analyze_text")
def analyze_text():
    text = request.args.get("text", "")
    if not text:
        return redirect(url_for("index"))

    summary = analyze_with_gpt(text)
    return render_template("dashboard.html", mode="txt", summary=summary, report=text)


# Fungsi analisis ke GPT
def analyze_with_gpt(text):
    prompt = f"Ringkas dan jelaskan isi laporan ini secara singkat untuk manajemen Bank Indonesia:\n\n{text}"

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    app.run(debug=True)
