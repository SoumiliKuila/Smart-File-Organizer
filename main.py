import streamlit as st
import os
import shutil
import pandas as pd
from pathlib import Path

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Smart File Organizer",
    page_icon="📁",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
.stApp {
    background: #0b1120;
    color: #f8fafc;
}

[data-testid="stSidebar"] {
    background: #111c32;
}

h1, h2, h3 {
    color: #f8fafc !important;
}

.hero {
    background: linear-gradient(120deg, #172d55, #263d73);
    padding: 28px;
    border-radius: 18px;
    border: 1px solid #36558a;
    margin-bottom: 22px;
}

.hero h1 {
    font-size: 34px;
    margin-bottom: 5px;
}

.hero p {
    color: #cbd5e1;
    margin-bottom: 0;
}

.stat-card {
    background: linear-gradient(135deg, #182844, #111c32);
    border: 1px solid #30466b;
    padding: 20px;
    border-radius: 15px;
    min-height: 115px;
}

.stat-label {
    color: #a9bad6;
    font-size: 14px;
}

.stat-value {
    font-size: 30px;
    font-weight: 800;
    color: #ffffff;
}

div.stButton > button {
    background: #2563eb;
    color: white;
    border: none;
    border-radius: 10px;
    min-height: 44px;
    font-weight: 600;
}

div.stButton > button:hover {
    background: #1d4ed8;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ---------------- FILE CATEGORIES ----------------
FILE_TYPES = {
    "PDFs": [".pdf"],
    "Word_Files": [".doc", ".docx"],
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp"],
    "Videos": [".mp4", ".mkv", ".mov", ".avi"],
    "Text_Files": [".txt"],
    "Others": []
}

def get_category(filename):
    extension = Path(filename).suffix.lower()

    for folder, extensions in FILE_TYPES.items():
        if folder != "Others" and extension in extensions:
            return folder

    return "Others"


def get_file_size(file_path):
    return round(file_path.stat().st_size / 1024, 2)


def get_unique_path(destination):
    """Avoid overwriting an existing file."""
    if not destination.exists():
        return destination

    counter = 1
    while True:
        new_name = (
            f"{destination.stem}_{counter}"
            f"{destination.suffix}"
        )
        new_path = destination.with_name(new_name)

        if not new_path.exists():
            return new_path

        counter += 1


# ---------------- SIDEBAR ----------------
st.sidebar.title("📁 Smart Organizer")
st.sidebar.caption("Automatic File Management")
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "About Project"]
)

st.sidebar.divider()
st.sidebar.info("Organize your files safely and easily.")

# ---------------- DASHBOARD ----------------
if page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <h1>📁 Smart File Organizer</h1>
        <p>Keep your computer clean, organized and clutter-free.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📂 Select Your Folder")

    folder_input = st.text_input(
        "Enter the folder path",
        placeholder=r"C:\Users\YourName\Downloads"
    )

    st.caption(
        "Example: C:\\Users\\YourName\\Downloads"
    )

    if folder_input.strip():

        folder_path = Path(folder_input.strip()).expanduser()

        if not folder_path.exists() or not folder_path.is_dir():
            st.error("Please enter a valid folder path.")

        else:
            files = [
                file for file in folder_path.iterdir()
                if file.is_file()
            ]

            # Prepare file details
            file_data = []

            for file in files:
                file_data.append({
                    "File Name": file.name,
                    "Category": get_category(file.name),
                    "Extension": file.suffix.lower() or "No extension",
                    "Size (KB)": get_file_size(file)
                })

            df = pd.DataFrame(
                file_data,
                columns=[
                    "File Name",
                    "Category",
                    "Extension",
                    "Size (KB)"
                ]
            )

            total_files = len(files)
            total_size = sum(
                file.stat().st_size for file in files
            ) / (1024 * 1024)

            category_counts = df["Category"].value_counts()

            # Statistics
            st.subheader("📊 File Statistics")

            c1, c2, c3 = st.columns(3)

            with c1:
                st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-label">Total Files</div>
                    <div class="stat-value">{total_files}</div>
                </div>
                """, unsafe_allow_html=True)

            with c2:
                st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-label">Total Size</div>
                    <div class="stat-value">{total_size:.2f} MB</div>
                </div>
                """, unsafe_allow_html=True)

            with c3:
                st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-label">Categories</div>
                    <div class="stat-value">{df["Category"].nunique()}</div>
                </div>
                """, unsafe_allow_html=True)

            st.write("")

            # Category summary
            st.subheader("📦 Category Overview")

            category_cols = st.columns(3)

            icons = {
                "PDFs": "📕",
                "Word_Files": "📝",
                "Images": "🖼️",
                "Videos": "🎬",
                "Text_Files": "📄",
                "Others": "📦"
            }

            for index, (category, count) in enumerate(
                category_counts.items()
            ):
                with category_cols[index % 3]:
                    st.metric(
                        f"{icons.get(category, '📁')} {category}",
                        count
                    )

            # File preview
            st.subheader("🔍 File Preview")

            if total_files == 0:
                st.info("No files found in this folder.")

            else:
                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

                st.subheader("📈 File Distribution")

                chart_data = (
                    df["Category"]
                    .value_counts()
                    .rename_axis("Category")
                    .reset_index(name="Files")
                )

                st.bar_chart(
                    chart_data,
                    x="Category",
                    y="Files"
                )

                # Organize button
                st.divider()

                st.subheader("🚀 Organize Your Files")

                st.warning(
                    "This action moves files into category folders. "
                    "Make sure you have a backup of important files."
                )

                confirm = st.checkbox(
                    "I have checked the preview and want to organize these files."
                )

                if st.button(
                    "📁 Organize Files Now",
                    use_container_width=True
                ):

                    if not confirm:
                        st.warning(
                            "Please confirm before organizing files."
                        )

                    else:
                        moved = 0
                        errors = []

                        progress = st.progress(0)

                        for index, file in enumerate(files):
                            try:
                                category = get_category(file.name)
                                destination_folder = (
                                    folder_path / category
                                )

                                destination_folder.mkdir(
                                    exist_ok=True
                                )

                                destination = get_unique_path(
                                    destination_folder / file.name
                                )

                                shutil.move(
                                    str(file),
                                    str(destination)
                                )

                                moved += 1

                            except OSError as error:
                                errors.append(
                                    f"{file.name}: {error}"
                                )

                            progress.progress(
                                (index + 1) / len(files)
                            )

                        st.success(
                            f"Successfully organized {moved} files!"
                        )

                        if errors:
                            st.warning(
                                f"{len(errors)} files could not be moved."
                            )
                            for error in errors:
                                st.write(error)

                        st.info(
                            "Refresh the page to view the updated folder."
                        )

# ---------------- ABOUT PROJECT ----------------
elif page == "About Project":

    st.title("ℹ️ About Smart File Organizer")

    st.write("""
    Smart File Organizer is a Python-based file management
    application designed to automatically organize files
    into different folders based on their extensions.

    ### Main Features

    - Automatic file classification
    - PDF and Word document organization
    - Image and video organization
    - File size statistics
    - File preview before organizing
    - Duplicate filename protection
    - Interactive dashboard

    ### Technologies Used

    - Python
    - Streamlit
    - Pandas
    - OS Module
    - Shutil Module
    - Pathlib Module

    ### Project Objective

    To reduce manual file management and save time by
    automatically organizing files into meaningful categories.
    """)

    st.success("Developed using Python and Streamlit.")