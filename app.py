import streamlit as st
import pandas as pd
import pickle
import requests

# =========================================
# PAGE CONFIG
# =========================================

st.set_page_config(
    page_title="Movie Recommendation System",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 Movie Recommendation System")
st.write("AI-Powered Movie Recommendation Engine")

# =========================================
# LOAD DATA
# =========================================

movies_dict = pickle.load(open('movie_dict.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)

similarity = pickle.load(open('similarity.pkl', 'rb'))

# =========================================
# TMDB API KEY
# =========================================

API_KEY = "bd6c7579e85f1c7263bc587677f277d6"

# =========================================
# FAST POSTER FETCH
# =========================================

@st.cache_data
def fetch_poster(movie_id):

    try:

        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US"

        response = requests.get(url, timeout=5)

        if response.status_code != 200:
            return None

        data = response.json()

        poster_path = data.get('poster_path')

        # Skip if poster missing
        if not poster_path:
            return None

        full_path = "https://image.tmdb.org/t/p/w500/" + poster_path

        return full_path

    except:
        return None


# =========================================
# TRAILER FETCH
# =========================================

@st.cache_data
def fetch_trailer(movie_id):

    try:

        url = f"https://api.themoviedb.org/3/movie/{movie_id}/videos?api_key={API_KEY}&language=en-US"

        response = requests.get(url, timeout=5)

        if response.status_code != 200:
            return None

        data = response.json()

        results = data.get("results", [])

        for video in results:

            if (
                video['site'] == 'YouTube'
                and video['type'] == 'Trailer'
            ):

                return f"https://www.youtube.com/watch?v={video['key']}"

        return None

    except:
        return None


# =========================================
# RECOMMEND FUNCTION
# =========================================

def recommend(movie):

    movie_index = movies[movies['title'] == movie].index[0]

    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:10]

    recommended_movies = []
    recommended_posters = []
    recommended_trailers = []

    for i in movies_list:

        movie_id = movies.iloc[i[0]].movie_id

        # Fetch poster
        poster = fetch_poster(movie_id)

        # Skip movie if poster missing
        if poster is None:
            continue

        # Add movie details
        recommended_movies.append(
            movies.iloc[i[0]].title
        )

        recommended_posters.append(
            poster
        )

        recommended_trailers.append(
            fetch_trailer(movie_id)
        )

        # Show only 5 movies
        if len(recommended_movies) == 5:
            break

    return (
        recommended_movies,
        recommended_posters,
        recommended_trailers
    )


# =========================================
# MOVIE DROPDOWN
# =========================================

selected_movie_name = st.selectbox(
    "Select a movie",
    movies['title'].values
)

# =========================================
# RECOMMEND BUTTON
# =========================================

if st.button('Recommend'):

    names, posters, trailers = recommend(selected_movie_name)

    cols = st.columns(len(names))

    for idx, col in enumerate(cols):

        with col:

            if idx < len(names):

                st.subheader(names[idx])

                st.image(
                    posters[idx],
                    use_container_width=True
                )

                if idx < len(trailers) and trailers[idx]:

                    st.markdown(
                        f"[▶ Watch Trailer]({trailers[idx]})"
                    )

                else:

                    st.write("Trailer not available")

# =========================================
# FOOTER
# =========================================

st.markdown("---")
st.write("Built with ❤️ using Streamlit and TMDB API")