# -*- coding: utf-8 -*-
"""
Created on Mon Sep  8 17:29:18 2025

@author: LENOVO
"""

# Importing necessary libraries
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Path to dataset
data_path = r"C:\Shravan pro\netflix_data_cleaned.csv"

# Load dataset if file exists
if os.path.exists(data_path):
    df = pd.read_csv(r"C:\Shravan pro\netflix_data_cleaned.csv")
    print("Data loaded successfully")
else:
    raise FileNotFoundError(f"File not found: {data_path}")

# Basic info
print("Dataset Info:")
df.info()
print(df.head())

# -------------------------------------------------------------------
# 🧹 Data Cleaning
# -------------------------------------------------------------------
# Remove duplicates
df.drop_duplicates(subset="show_id", keep="first", inplace=True)

# Convert date_added to datetime
df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")

# Extract additional time features
df["month_added"] = df["date_added"].dt.month_name()
df["year_added"] = df["date_added"].dt.year
df["day_added"] = df["date_added"].dt.day_name()

# -------------------------------------------------------------------
# 📊 Data Analysis
# -------------------------------------------------------------------
# Count by show type
types = df["type"].value_counts().reset_index()
types.columns = ["type", "count"]

# Top 10 directors
show_director = df.groupby(["director", "type"])["director"].count().reset_index(name="show_count")
top10_directors = show_director[show_director["show_count"] >= 12]

# Top 20 countries
show_origin = df.groupby(["country", "type"])["type"].count().reset_index(name="show_count")
top20_country = show_origin[show_origin["show_count"] >= 81]

# Top 20 genres
show_genre = df.groupby(["listed_in", "type"])["type"].count().reset_index(name="show_genre_count")
top20_genre = show_genre[show_genre["show_genre_count"] >= 110]

# Ratings distribution
show_rating = df.groupby(["rating", "type"])["rating"].count().reset_index(name="ratings_count")

# Movies & TV separately
rating_movie = show_rating[show_rating["type"] == "Movie"].set_index("rating")
rating_TV = show_rating[show_rating["type"] == "TV Show"].set_index("rating")

# Duration distribution
dsc = df.groupby(["duration", "type"])["type"].count().reset_index(name="count")

# Release trends
release_month = df.groupby(["month_added", "type"])["type"].count().reset_index(name="release_count")
release_year = df.groupby(["year_added", "type"])["type"].count().reset_index(name="release_count")
release_day = df.groupby(["day_added", "type"])["type"].count().reset_index(name="release_count")

# -------------------------------------------------------------------
# 📈 Visualization
# -------------------------------------------------------------------

# Pie chart: Show types
colors = ['#ff9999', '#66b3ff']
types.set_index("type").plot.pie(
    y="count", autopct="%.1f%%", shadow=True, figsize=(6, 6), colors=colors, legend=False
)
plt.title("Types of Shows", fontsize=18)
plt.ylabel("")
plt.show()

# Histogram: Distribution of release years
plt.figure(figsize=(10, 6))
sns.histplot(df["release_year"], bins=20, kde=False, color="blue")
plt.title("Distribution of Netflix Releases by Year", fontsize=16)
plt.xlabel("Release Year")
plt.ylabel("Count")
plt.grid(True)
plt.show()

# Count of titles by rating
plt.figure(figsize=(12, 6))
sns.countplot(y="rating", data=df, hue="rating", palette="viridis", order=df["rating"].value_counts().index, legend=False)
plt.title("Count of Netflix Titles by Rating", fontsize=16)
plt.xlabel("Count")
plt.ylabel("Rating")
plt.show()

# Barplot: Top 20 countries
plt.figure(figsize=(20, 10))
sns.barplot(x="country", y="show_count", hue="type", data=top20_country)
plt.title("Top 20 Countries by Show Count", fontsize=18)
plt.xticks(rotation=45)
plt.show()

# Barplot: Top 20 genres
plt.figure(figsize=(20, 10))
sns.barplot(x="listed_in", y="show_genre_count", hue="type", data=top20_genre)
plt.title("Top 20 Genres by Show Count", fontsize=18)
plt.xticks(rotation=65)
plt.show()

# Pie chart: Overall ratings
explode = [0.05] * len(show_rating["rating"].unique())
show_rating.groupby("rating")["ratings_count"].sum().plot.pie(
    autopct="%.1f%%", figsize=(10, 10), pctdistance=0.8, explode=explode
)
plt.title("Overall Ratings Distribution", fontsize=18)
plt.ylabel("")
plt.show()

# Pie chart: Movie ratings
explode = [0.05] * len(rating_movie)
rating_movie.plot.pie(
    y="ratings_count", autopct="%.1f%%", figsize=(10, 10), pctdistance=0.8, explode=explode
)
plt.title("Movie Ratings Distribution", fontsize=18)
plt.ylabel("")
plt.show()

# Pie chart: TV Show ratings
explode = [0.05] * len(rating_TV)
rating_TV.plot.pie(
    y="ratings_count", autopct="%.1f%%", figsize=(10, 10), pctdistance=0.8, explode=explode
)
plt.title("TV Show Ratings Distribution", fontsize=18)
plt.ylabel("")
plt.show()

# Barplot: Releases by month
plt.figure(figsize=(12, 6))
sns.barplot(x="month_added", y="release_count", hue="type", data=release_month)
plt.title("Releases by Month", fontsize=16)
plt.xticks(rotation=45)
plt.show()

# Lineplot: Releases per year
plt.figure(figsize=(12, 6))
sns.lineplot(x="year_added", y="release_count", hue="type", style="type", markers=True, data=release_year)
plt.title("Releases per Year", fontsize=16)
plt.xlabel("Year")
plt.ylabel("Count")
plt.show()

# Barplot: Releases by day of week
plt.figure(figsize=(12, 6))
sns.barplot(x="day_added", y="release_count", hue="type", data=release_day)
plt.title("Releases by Day of Week", fontsize=16)
plt.show()
