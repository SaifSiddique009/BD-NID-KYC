# Bangladesh NID KYC System

![Python](https://img.shields.io/badge/Python-3.9+-blue?style=for-the-badge&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.33-ff4b4b?style=for-the-badge&logo=streamlit)
![Google Cloud](https://img.shields.io/badge/Google_Cloud-4285F4?style=for-the-badge&logo=google-cloud)
![Supabase](https://img.shields.io/badge/Supabase-3ECF8E?style=for-the-badge&logo=supabase)

A full-stack web application that automates the Know Your Customer (KYC) process for Bangladesh National ID (NID) cards. This tool allows users to upload NID images, automatically extracts the information using AI, and saves the structured data to a database after validation.

## 🚀 Live Demo

🔗 **[Access the live application here](https://bd-nid-kyc.onrender.com)**

*(Note: The free tier on Render may cause the app to spin down. The first load might be slow.)*

---

## 📋 Features

-   **🖼️ Dual Image Upload:** Securely upload the front and back images of an NID card.
-   **🤖 AI-Powered OCR:** Utilizes **Google Cloud Vision API** to perform high-accuracy text extraction from the images.
-   **🧠 Intelligent Parsing:** Leverages the **Google Gemini Pro** model to parse the unstructured OCR text into a clean, validated JSON format.
-   **📝 Interactive Form:** The extracted data automatically populates an editable form, allowing users to review and correct information.
-   **🔒 Duplicate Prevention:** Checks the database to ensure the same NID number is not saved twice.
-   **💾 Secure Data Storage:** Saves the final, verified information to a **Supabase (PostgreSQL)** database.
-   **☁️ Cloud-Native:** Fully designed for and deployed on modern cloud infrastructure (Render).

---

## 🛠️ Tech Stack & Architecture

This project is built with a modern, serverless-friendly stack, prioritizing free-tier services for cost-effective operation.

-   **Frontend:** [Streamlit](https://streamlit.io/)
-   **OCR Service:** [Google Cloud Vision API](https://cloud.google.com/vision)
-   **Data Parser:** [Google Gemini API](https://ai.google.dev/)
-   **Database:** [Supabase](https://supabase.com/) (PostgreSQL)
-   **Deployment:** [Render.com](https://render.com/)
---

## ⚙️ Local Setup and Installation

### Prerequisites

-   Python 3.9 or higher
-   A Google Cloud Platform (GCP) account with billing enabled (free trial is sufficient).
-   A Supabase account.
-   A GitHub account.

### Installation Steps

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/SaifSiddique009/BD-NID-KYC.git
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    # For Windows
    python -m venv venv
    venv\Scripts\activate

    # For MacOS/Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure Environment Variables:**
    Create a file named `.env` in the root of the project directory. Copy the contents of `.env.example` (or the block below) into it and fill in your actual credentials.

    **⚠️ IMPORTANT:** The `.env` file contains sensitive information. It is included in `.gitignore` and should **never** be committed to version control.

    ```dotenv
    # .env file content

    # Google Cloud Credentials
    # This path points to your service account JSON key file.
    GOOGLE_APPLICATION_CREDENTIALS="config/gcp-vision-credentials.json"
    # Your API key for the Gemini API.
    GEMINI_API_KEY="your_gemini_api_key_here"

    # Supabase Credentials
    # The URL of your Supabase project.
    SUPABASE_URL="https://your_project_url.supabase.co"
    # The public 'anon' key for your Supabase project.
    SUPABASE_KEY="your_supabase_anon_key_here"
    ```

5.  **Add GCP Credentials File:**
    -   Create a folder named `config` in the project root.
    -   Place your downloaded GCP Service Account JSON key inside this folder.
    -   Rename the file to `gcp-vision-credentials.json`.

---

## ▶️ Running the Application

Once the setup is complete, you can run the Streamlit application with a single command:

```bash
streamlit run app.py
```

The application will be available in your browser at `http://localhost:8501`.

---

## 🚀 Deployment

This application is configured for easy deployment on platforms like [Render](https://render.com/).

-   **Build Command:** `pip install -r requirements.txt`
-   **Start Command:** `streamlit run app.py`
-   **Environment Variables:** All variables from the `.env` file must be added to the deployment service's environment settings.
-   **Secret File:** The GCP credentials (`gcp-vision-credentials.json`) should be added as a "Secret File" at the path `config/gcp-vision-credentials.json`.