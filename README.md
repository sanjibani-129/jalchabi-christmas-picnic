# 🎄 Jalchabi Eco Resort — 360° 3D Christmas Picnic Invitation

An interactive **360° Orbit 3D Web Invitation** for our **Christmas Get-Together & Winter Picnic** on **25th December 2026** at **Jalchabi Eco Resort** (Haroa, West Bengal), powered by a single-file **Python** server and a **Three.js + GSAP + Tailwind CSS** 3D frontend.

## ✨ Key Features

* **360° Orbit & Storyline Camera:** Smooth mouse/touch drag rotation, pinch/button zoom, GSAP-animated storyline chapters, and quick-jump buttons to every zone.
* **Daytime Resort 3D Environment:** Lush green lawns, cobblestone walkways, lotus pond, lakeside blue gazebo on stilts, stone & green-roofed cottages, thatched huts, and a bubbling jacuzzi pool.
* **Interactive 3D Animations & Figures:**
  * **Lake Boating:** Animated 3D paddle boats gliding across the lake (click for wave boost & details).
  * **Children's Park & Play:** Orange spiral slide, swing set, spinning merry-go-round, and kids playing ball on the lawn.
  * **Men's Lawn Cricket:** Animated bowler, batsman, wicketkeeper, and red ball (click to hit a live 3D **SIXER!** with confetti).
  * **Women Singing & Laughing:** Animated figures in the lakeside gazebo with rising 3D musical notes.
  * **Picnic Mat, Evening Tea & Gift Box:** Interactive crimson gift box that pops open to reveal the invitation, steaming evening tea setup, and a decorated outdoor Christmas tree with musical ornaments.
* **Picnic Moodboard:** Curated visual cards covering Resort Grounds, Boating & Jacuzzi Pool, Family Lunch, Women Singing, Kids Park, Cricket, and Evening Tea (with optional local photo loader).
* **Live GPS Map:** Embedded map pinned to *Jalchabi Eco Resort, Gorerdanga, Haroa, West Bengal 743425* with one-tap Google Maps directions and address copy.
* **Python-Backed RSVP:** Interactive **"I'M IN!"** and **"LET ME CHECK!"** responses saved persistently to `rsvps.json` via `/api/rsvp`.
* **Mobile & PWA Ready:** Full-screen touch-friendly HUD, `touch-action: none` canvas orbit, and "Add to Home Screen" manifest support.

## 🛠️ Tech Stack

* **Backend:** Python 3 Standard Library (`http.server`, `json`, zero external `pip` dependencies)
* **3D & Animation:** Three.js (`OrbitControls`), GSAP, Canvas Confetti, Web Audio API
* **Styling:** Tailwind CSS (CDN)

## 🚀 Run Locally

```bash
python app.py