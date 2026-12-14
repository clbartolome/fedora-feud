# 🧠 Fedora Feud

**Fedora Feud** is a fun, interactive **Family Feud–style quiz game** built with [Streamlit](https://streamlit.io/).  
This edition is **Red Hatters vs Sales Assistant**: tap answers to reveal them, score both sides, and race the AI.

Perfect for team-building sessions, workshops, or events!

---

## 🚀 Features

- 🎮 **Red Hatters vs Sales Assistant** — humans vs the AI, scored live.
- 🧾 **JSON-based questions** — mark which answers the AI already got (`"ai": true`).
- 🟢 **Tap to reveal** — Red Hatters fill the left half (green), Sales Assistant the right (purple). **Reveal remaining** gives leftover AI answers to Sales Assistant; other leftovers show with no fill and no points.
- 🪄 **Modern, glass-style UI** — clean and responsive design.
- 🐳 **Container-ready** — runs easily with **Podman** or **Docker**.

---

## 🧩 Project Structure

```
fedora-feud/
│
├── family_feud_streamlit.py   # Main Streamlit app
├── questions.json             # Game questions & answers
├── fedora_feud.png            # Logo displayed in the app
└── Dockerfile / Containerfile # For containerized builds
```

---

## ⚙️ How to Run Locally

### 1. Install dependencies

```bash
pip install streamlit
```

### 2. Run the app

```bash
streamlit run family_feud_streamlit.py
```

Then open your browser at:
```
http://localhost:8501
```

---

## 🧱 Building & Running in a Container

You can use either **Podman** or **Docker**.

### Build the image

```bash
podman build -t fedora-feud:3.4 .
```

### Run the container

```bash
podman run -p 8501:8501 fedora-feud:3.4
```

Then visit:
```
http://localhost:8501
```

---

## 🧾 Questions File Format

The `files/questions.json` file defines the quiz as a list of rounds.  
Each round has a **title**, a **description** (shown on the round menu) and **questions**. Each answer has **text**, **points**, and **`ai`**: `true` if Sales Assistant already got that answer, `false` if only Red Hatters score it when tapped.

```json
{
  "rounds": [
    {
      "title": "Round 1",
      "description": "A short summary of what this round covers.",
      "questions": [
        {
          "prompt": "Name something people double-check before leaving home",
          "answers": [
            {"text": "Keys", "points": 32, "ai": true},
            {"text": "Phone", "points": 27, "ai": false},
            {"text": "Wallet", "points": 18, "ai": false}
          ]
        }
      ]
    }
  ]
}
```

Players pick remaining rounds from the menu in any order. **Reveal remaining** awards leftover `ai: true` answers to Sales Assistant only; leftover human answers are shown with no color and do not score.

---

## 🎨 Customization

- **Logo:** replace `fedora_feud.png` with your own image (same filename).
- **Theme color:** update the RGB value in the CSS block near the top of the Python file.

---

## ☁️ Running in OCP (using Quay.io)

For this section we're using [Quay.io](https://quay.io):

```bash
podman tag fedora-feud:3.4 quay.io/calopezb/fedora-feud:3.4
podman login quay.io
podman push quay.io/calopezb/fedora-feud:3.4
```

Then you can pull and run it anywhere with:

```bash
podman run -p 8501:8501 quay.io/calopezb/fedora-feud:3.4
```

To start the app in OCP:

```bash
# Create a project
oc new-project fedora-feud

# Deploy the app
oc new-app --image=quay.io/calopezb/fedora-feud:3.4 --name=fedora-feud

# Expose the app
oc expose svc fedora-feud --port 8501  

# (Optional) Override questions.json only — do not mount over the whole files/
# directory or the Sales Assistant markdown under files/sales_assistance/ disappears
# and the overlay will type the question but never stream the answer.
oc create cm --from-file=files/questions.json questions
oc set volume deploy fedora-feud --add --name questions --type configmap \
  --configmap-name questions \
  --mount-path /opt/app-root/src/files/questions.json \
  --sub-path questions.json
```

---

## 🏁 Credits

Built by **Carlos López Bartolomé**  
Designed for **Red Hat team events** ❤️  
UI and functionality inspired by *Family Feud*.