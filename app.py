import json
import mimetypes
import os
import socket
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Timer

HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", 8000))
RSVP_FILE = "rsvps.json"


def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return "127.0.0.1"


def find_resort_image(stem):
    folders = [".", "images", "static"]
    exts = [".jpg", ".jpeg", ".png", ".webp"]
    for folder in folders:
        for ext in exts:
            candidate = os.path.join(folder, f"{stem}{ext}")
            if os.path.isfile(candidate):
                return candidate
    return None


MANIFEST_JSON = json.dumps(
    {
        "name": "Jalchabi Christmas Picnic 2026",
        "short_name": "Jalchabi Picnic",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0a1912",
        "theme_color": "#12291e",
        "orientation": "any",
    }
)


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover" />
  <meta name="theme-color" content="#12291e" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
  <meta name="mobile-web-app-capable" content="yes" />
  <link rel="manifest" href="/manifest.json" />
  <title>Christmas Get-Together & Winter Picnic — Jalchabi Eco Resort</title>

  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Caveat:wght@600;700&family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />

  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {
      theme: {
        extend: {
          colors: {
            pine: { 950: '#0a1912', 900: '#12291e', 800: '#1a3a2b', 700: '#24503b' },
            crimson: { 700: '#8a131b', 600: '#a81c24', 500: '#c92a34' },
            cream: { 50: '#fdfbf7', 100: '#faf4e8', 200: '#f2e6d0' },
            gold: { 300: '#f3d88c', 400: '#e2bc5b', 500: '#c99b32' }
          },
          fontFamily: {
            display: ['"Cormorant Garamond"', 'Georgia', 'serif'],
            sans: ['"Plus Jakarta Sans"', 'system-ui', 'sans-serif'],
            hand: ['"Caveat"', 'cursive']
          }
        }
      }
    };
  </script>

  <style>
    html, body {
      margin: 0;
      padding: 0;
      width: 100%;
      height: 100%;
      overflow: hidden;
      overscroll-behavior: none;
      background: #87cefa;
      font-family: 'Plus Jakarta Sans', sans-serif;
      user-select: none;
      -webkit-tap-highlight-color: transparent;
    }
    #canvas-container {
      position: fixed;
      inset: 0;
      z-index: 0;
      touch-action: none;
    }
    .card-surface {
      background-color: #faf4e8;
      background-image: linear-gradient(180deg, #fdfbf7 0%, #f7efe0 100%);
    }
    .shadow-elevated {
      box-shadow: 0 22px 48px -14px rgba(10, 32, 20, 0.35);
    }
    .no-scrollbar::-webkit-scrollbar {
      display: none;
    }
    .no-scrollbar {
      -ms-overflow-style: none;
      scrollbar-width: none;
    }
  </style>

  <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/canvas-confetti@1.9.3/dist/confetti.browser.min.js"></script>

  <script type="importmap">
    {
      "imports": {
        "three": "https://unpkg.com/three@0.170.0/build/three.module.js",
        "three/addons/": "https://unpkg.com/three@0.170.0/examples/jsm/"
      }
    }
  </script>
</head>
<body class="text-pine-950">
  <div id="canvas-container"></div>

  <!-- HUD Overlay -->
  <div class="fixed inset-0 z-20 pointer-events-none flex flex-col justify-between p-3 sm:p-4 md:p-6">
    <!-- Top Bar -->
    <header class="flex flex-col sm:flex-row sm:items-start justify-between gap-2 sm:gap-3">
      <div class="pointer-events-auto flex items-center justify-between sm:justify-start gap-2.5 px-3 py-2 sm:px-4 sm:py-2.5 rounded-2xl bg-pine-950/80 backdrop-blur-md border border-white/25 shadow-lg text-cream-50">
        <div class="flex items-center gap-2.5">
          <div class="w-8 h-8 sm:w-9 sm:h-9 rounded-xl bg-crimson-600 flex items-center justify-center text-gold-300 font-display font-bold text-base sm:text-lg">
            25
          </div>
          <div>
            <p class="text-[10px] sm:text-[11px] uppercase tracking-[0.18em] text-gold-300 font-semibold">
              Jalchabi Eco Resort • Haroa
            </p>
            <h1 class="font-display text-sm sm:text-base md:text-lg font-semibold text-cream-50 leading-tight">
              Christmas Day Picnic • 2026
            </h1>
          </div>
        </div>
        <button id="btn-sound-mobile" class="sm:hidden px-2.5 py-1.5 rounded-lg text-[11px] font-semibold bg-white/10 text-gold-300">
          Sound: ON
        </button>
      </div>

      <div class="pointer-events-auto flex items-center justify-start sm:justify-end gap-1.5 sm:gap-2 overflow-x-auto no-scrollbar pb-0.5">
        <button id="btn-orbit-mode" class="shrink-0 px-3 py-1.5 sm:px-3.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-semibold bg-pine-950/80 text-cream-100 border border-white/20 backdrop-blur-md hover:bg-pine-900 transition-all">
          Story Scroll
        </button>
        <button id="btn-moodboard" class="shrink-0 px-3 py-1.5 sm:px-3.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-semibold bg-cream-50 text-pine-950 hover:bg-white border border-gold-400/70 shadow-md transition-all">
          Moodboard
        </button>
        <button id="btn-gps-map" class="shrink-0 px-3 py-1.5 sm:px-3.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-semibold bg-emerald-700 hover:bg-emerald-600 text-cream-50 border border-emerald-400/40 shadow-md transition-all">
          GPS Map
        </button>
        <button id="btn-rsvp" class="shrink-0 px-3.5 py-1.5 sm:px-4 sm:py-2 rounded-xl text-[11px] sm:text-xs font-bold bg-crimson-600 hover:bg-crimson-500 text-cream-50 border border-gold-300/50 shadow-lg transition-all">
          RSVP <span id="rsvp-badge" class="ml-0.5 text-gold-300"></span>
        </button>
        <button id="btn-sound" class="hidden sm:inline-flex shrink-0 px-3 py-2 rounded-xl text-xs font-semibold bg-pine-950/80 text-gold-300 border border-white/20 backdrop-blur-md hover:bg-pine-900 transition-all">
          Sound: ON
        </button>
      </div>
    </header>

    <!-- Right Progress Rail + Zoom -->
    <div class="flex items-center justify-end my-auto">
      <div class="pointer-events-auto flex flex-col items-center gap-2">
        <div id="chapter-dots" class="flex flex-col gap-2 p-2 rounded-full bg-pine-950/75 backdrop-blur-md border border-white/20"></div>
        <div class="flex flex-col gap-1 p-1 rounded-xl bg-pine-950/75 text-cream-50 backdrop-blur-md border border-white/20">
          <button id="btn-zoom-in" class="w-7 h-7 rounded-lg hover:bg-white/15 font-bold">+</button>
          <button id="btn-zoom-out" class="w-7 h-7 rounded-lg hover:bg-white/15 font-bold">−</button>
        </div>
      </div>
    </div>

    <!-- Bottom Quick 3D Zone Jumps -->
    <div class="flex flex-col items-center gap-1.5">
      <div id="quick-zones" class="pointer-events-auto flex items-center justify-start sm:justify-center gap-1.5 max-w-full overflow-x-auto no-scrollbar px-1"></div>
      <div class="px-3.5 py-1 rounded-full bg-pine-950/75 backdrop-blur-md border border-white/20 text-[10px] sm:text-[11px] text-cream-100 text-center">
        Swipe / drag 360° • Tap Boats, Kids, Cricket, Singing Women, or Gift Box
      </div>
    </div>
  </div>

  <!-- Storyline Chapter Panel -->
  <div class="fixed bottom-16 left-3 right-14 sm:left-8 sm:right-auto sm:bottom-20 sm:max-w-md z-20 pointer-events-none">
    <div class="pointer-events-auto relative card-surface text-pine-950 rounded-2xl p-3.5 sm:p-5 md:p-6 shadow-elevated border border-gold-400/50">
      <div class="flex items-center justify-between gap-2 mb-1">
        <span id="chap-tag" class="text-[10px] sm:text-[11px] font-bold uppercase tracking-[0.18em] text-crimson-600"></span>
        <span class="font-hand text-sm sm:text-lg font-bold text-pine-700">25 • 12 • 2026</span>
      </div>

      <h2 id="chap-title" class="font-display text-xl sm:text-2xl md:text-3xl font-bold text-pine-950 leading-tight"></h2>
      <p id="chap-sub" class="mt-1 sm:mt-2 text-[11px] sm:text-xs md:text-sm text-pine-800/90 leading-snug sm:leading-relaxed line-clamp-2 sm:line-clamp-none"></p>

      <div class="mt-2.5 sm:mt-4 flex flex-wrap items-center justify-between gap-2 pt-2 sm:pt-3 border-t border-pine-900/10">
        <div id="chap-cta-wrap" class="flex items-center gap-2"></div>
        <div class="flex items-center gap-1.5 ml-auto">
          <button id="btn-prev" class="px-2.5 py-1.5 rounded-xl bg-pine-900/10 hover:bg-pine-900/20 disabled:opacity-35 text-pine-950 text-xs font-bold">
            ←
          </button>
          <button id="btn-next" class="px-3 py-1.5 rounded-xl bg-pine-900 hover:bg-pine-800 disabled:opacity-35 text-cream-50 text-xs font-semibold">
            Next →
          </button>
        </div>
      </div>
    </div>
  </div>

  <!-- Detail Modal -->
  <div id="detail-modal" class="hidden fixed inset-0 z-40 flex items-center justify-center p-4 bg-pine-950/65 backdrop-blur-sm">
    <div id="detail-card" class="relative max-w-lg w-full max-h-[88vh] overflow-y-auto card-surface text-pine-950 rounded-2xl p-5 sm:p-6 md:p-8 shadow-elevated border-2 border-gold-300/70"></div>
  </div>

  <!-- Family Moodboard Modal -->
  <div id="moodboard-modal" class="hidden fixed inset-0 z-40 flex items-center justify-center p-3 md:p-6 bg-pine-950/75 backdrop-blur-md">
    <div class="relative max-w-5xl w-full max-h-[90vh] overflow-y-auto card-surface text-pine-950 rounded-3xl p-4 sm:p-6 md:p-8 shadow-elevated border-2 border-gold-300/60">
      <div class="flex flex-wrap items-start justify-between gap-4 pb-4 border-b border-pine-900/15">
        <div>
          <p class="text-xs font-bold uppercase tracking-[0.2em] text-crimson-600">Jalchabi Eco Resort • 25 December 2026</p>
          <h2 class="font-display text-2xl sm:text-3xl md:text-4xl font-bold text-pine-950 mt-1">Jalchabi Resort & Picnic Moodboard</h2>
          <p class="text-xs sm:text-sm text-pine-800 mt-1">
            Sunny resort grounds, lake boating, jacuzzi pool, family picnic, women singing, kids park, cricket & evening tea.
          </p>
        </div>
        <div class="flex items-center gap-2">
          <label class="cursor-pointer px-3.5 py-2 rounded-xl bg-pine-900 text-cream-50 text-xs font-semibold hover:bg-pine-800 transition-all">
            Load Photos (1–3)
            <input id="upload-resort-photos" type="file" accept="image/*" multiple class="hidden" />
          </label>
          <button id="close-moodboard" class="px-3 py-1.5 rounded-full bg-pine-900/10 hover:bg-pine-900/20 text-pine-950 font-bold text-sm">✕</button>
        </div>
      </div>

      <div id="moodboard-tabs" class="mt-4 flex flex-wrap gap-2"></div>
      <div id="moodboard-grid" class="mt-6 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6"></div>
    </div>
  </div>

  <!-- GPS Map Modal -->
  <div id="gps-modal" class="hidden fixed inset-0 z-50 flex items-center justify-center p-4 bg-pine-950/75 backdrop-blur-md">
    <div class="relative max-w-2xl w-full max-h-[90vh] overflow-y-auto card-surface text-pine-950 rounded-3xl p-5 md:p-7 shadow-elevated border-2 border-emerald-600/40">
      <button id="close-gps" class="absolute top-4 right-4 px-2.5 py-1 rounded-full bg-pine-900/10 hover:bg-pine-900/20 font-bold text-sm">✕</button>

      <p class="text-xs font-bold uppercase tracking-[0.2em] text-emerald-700">GPS Location & Directions</p>
      <h2 class="font-display text-3xl font-bold text-pine-950 mt-0.5">Jalchabi Eco Resort</h2>
      <p id="gps-address-text" class="text-xs md:text-sm text-pine-800 mt-1">
        Jhanjha Biswaspara, Gorerdanga, Haroa, North 24 Parganas, West Bengal — Pin 743425
      </p>

      <div class="mt-4 rounded-2xl overflow-hidden border border-pine-900/15 shadow-inner bg-emerald-50 h-60 sm:h-64 md:h-72">
        <iframe
          title="Jalchabi Eco Resort GPS Map"
          class="w-full h-full border-0"
          loading="lazy"
          referrerpolicy="no-referrer-when-downgrade"
          src="https://maps.google.com/maps?q=Jalchabi+Eco+Resort,+Haroa,+West+Bengal+743425&t=&z=14&ie=UTF8&iwloc=&output=embed"
        ></iframe>
      </div>

      <div class="mt-4 flex flex-wrap items-center justify-between gap-3">
        <div class="text-xs text-pine-800">
          <span class="font-bold text-crimson-600">Approx. 1 hr from Kolkata / Newtown</span> • Free guest parking at resort gate
        </div>
        <div class="flex flex-wrap gap-2">
          <button id="btn-copy-address" class="px-4 py-2 rounded-xl bg-pine-900/10 hover:bg-pine-900/20 text-pine-950 text-xs font-bold transition-all">
            Copy Address
          </button>
          <a
            href="https://www.google.com/maps/search/?api=1&query=Jalchabi+Eco+Resort+Gorerdanga+Haroa+West+Bengal+743425"
            target="_blank"
            rel="noopener noreferrer"
            class="px-4 py-2 rounded-xl bg-emerald-700 hover:bg-emerald-600 text-cream-50 text-xs font-bold shadow transition-all"
          >
            Open GPS Directions →
          </a>
        </div>
      </div>
    </div>
  </div>

  <!-- Interactive RSVP Modal -->
  <div id="rsvp-modal" class="hidden fixed inset-0 z-50 flex items-center justify-center p-4 bg-pine-950/75 backdrop-blur-md">
    <div class="relative max-w-lg w-full max-h-[90vh] overflow-y-auto card-surface text-pine-950 rounded-3xl p-5 sm:p-6 md:p-8 shadow-elevated border-2 border-gold-300/70">
      <button id="close-rsvp" class="absolute top-4 right-4 px-2.5 py-1 rounded-full bg-pine-900/10 hover:bg-pine-900/20 font-bold text-sm">✕</button>

      <div class="text-center">
        <p class="text-xs font-bold uppercase tracking-[0.22em] text-crimson-600">See You On The 25th!</p>
        <h2 class="font-display text-3xl md:text-4xl font-bold text-pine-950 mt-1">Reserve Your Picnic Spot</h2>
        <p class="text-xs md:text-sm text-pine-800 mt-1">25th December 2026 • Jalchabi Eco Resort</p>
      </div>

      <div id="rsvp-body" class="mt-5"></div>
    </div>
  </div>

  <script type="module">
    import * as THREE from 'three';
    import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

    // ------------------------------------------------------------------
    // STORYLINE CHAPTERS & QUICK ZONES
    // ------------------------------------------------------------------
    const CHAPTERS = [
      {
        id: 0,
        tag: 'Chapter I • Sunny Welcome',
        headline: 'Something magical is coming...',
        subtext: 'Orbit 360° in broad daylight over Jalchabi Eco Resort—lush green lawns, lake boating, jacuzzi pool, cottages, kids park, cricket & singing.',
        cameraPos: [0, 8.2, 18.5],
        targetPos: [0, 1.4, 0],
        hint: 'Drag to orbit 360° • Tap Boats, Figures & Resort!'
      },
      {
        id: 1,
        tag: 'Chapter II • The Invitation',
        headline: "LET'S MAKE THIS CHRISTMAS SPECIAL!",
        subtext: 'Tap the crimson Christmas gift box on the green picnic lawn to unseal your 25th December invitation.',
        cameraPos: [3.8, 2.8, 7.6],
        targetPos: [1.9, 0.85, 3.2],
        cta: { label: 'Unbox Invite', action: 'gift' }
      },
      {
        id: 2,
        tag: 'Chapter III • Children’s Park & Lake Boating',
        headline: 'Park Fun & Boating on the Lake',
        subtext: 'Kids racing on the orange spiral slide, merry-go-round, swings & grass while families enjoy boating across the calm blue lake.',
        cameraPos: [-6.4, 3.4, 10.2],
        targetPos: [-2.6, 1.0, 4.8],
        hint: 'Tap the 3D Children or Paddle Boats!'
      },
      {
        id: 3,
        tag: 'Chapter IV • Cricket & Lakeside Singing',
        headline: 'Men Cricket & Women Singing & Laughing',
        subtext: 'Men playing cricket on the sunny resort lawn while women sing, clap, and laugh in the blue lakeside gazebo. Tap the batsman for a SIX!',
        cameraPos: [9.0, 3.8, 3.4],
        targetPos: [4.8, 1.1, -1.5],
        cta: { label: 'Bowl & Hit a Six!', action: 'cricket' }
      },
      {
        id: 4,
        tag: 'Chapter V • Picnic, GPS & RSVP',
        headline: 'SEE YOU ON THE 25TH!',
        subtext: 'Evening tea on the tartan lawn mat beside the decorated Christmas tree. Check the GPS Map & confirm your RSVP!',
        cameraPos: [-2.4, 4.3, 10.8],
        targetPos: [-0.8, 2.0, -0.2],
        cta: { label: 'Confirm RSVP', action: 'rsvp' }
      }
    ];

    const QUICK_ZONES = [
      { label: 'Lake & Boating', cam: [-11.5, 4.5, -1.2], tgt: [-7.8, 0.7, -5.5] },
      { label: 'Kids Park', cam: [-6.4, 3.3, 10.2], tgt: [-2.6, 1.0, 4.8] },
      { label: 'Men Cricket', cam: [9.0, 3.6, 2.8], tgt: [4.8, 1.0, -1.6] },
      { label: 'Women Singing', cam: [-3.2, 3.3, -1.6], tgt: [-7.2, 1.3, -5.2] },
      { label: 'Jacuzzi & Cottages', cam: [11.0, 4.4, -1.8], tgt: [6.4, 1.0, -5.6] },
      { label: 'Tea & Tree', cam: [-5.6, 2.9, 5.4], tgt: [-2.2, 1.0, 1.6] }
    ];

    const OBJECT_DETAILS = {
      gift: {
        badge: 'Official Invitation',
        title: "You're Invited to Celebrate!",
        subtitle: 'Christmas Get-Together & Winter Picnic',
        stamp: '25 DEC • 2026',
        sections: [
          { label: 'Event', value: 'Christmas Get-Together & Winter Picnic' },
          { label: 'Date & Time', value: 'Friday, 25th December 2026 • 11:00 AM Onwards' },
          { label: 'Venue', value: 'Jalchabi Eco Resort, Gorerdanga, Haroa, West Bengal' },
          { label: 'Highlights', value: 'Lake boating, jacuzzi pool, kids park, lawn cricket, women singing & evening tea' }
        ],
        note: 'Tap GPS Map in the top bar for live Google Maps directions!'
      },
      boating: {
        badge: 'Lake & Pool Activity',
        title: 'Boating & Jacuzzi Pool',
        subtitle: 'Peaceful paddle boats & relaxing jacuzzi pool at Jalchabi',
        stamp: 'BOATING',
        sections: [
          { label: 'Lake Boating', value: 'Family paddle boats & row boats gliding across the calm water body' },
          { label: 'Jacuzzi Pool', value: 'Refreshing resort pool area right near the stone cottages' }
        ],
        note: 'Life jackets provided at the lakeside jetty for both kids and adults!'
      },
      children: {
        badge: 'Kids Zone',
        title: 'Children Playing in the Park',
        subtitle: 'Orange spiral slide, swings, merry-go-round & grassy lawn',
        stamp: 'KIDS PARK',
        sections: [
          { label: 'Park Rides', value: 'Spiral orange slide, twin swings, spinning merry-go-round & open green grass' },
          { label: 'Games', value: 'Ball catch, musical chairs & Santa treat bags for every child' }
        ],
        note: 'Safe fenced green park right beside the resort cottages!'
      },
      cricket: {
        badge: 'Lawn Sports',
        title: 'Men Playing Cricket!',
        subtitle: 'Sunny afternoon match on the manicured green lawn',
        stamp: 'SIXER!',
        sections: [
          { label: 'Match Time', value: '1:30 PM – 4:00 PM on the open green resort pitch' },
          { label: 'Format', value: 'Friendly 8-over family teams with wooden stumps & tennis ball' }
        ],
        note: 'Tap the cricket players anytime in 3D to bowl and hit a SIX!'
      },
      women: {
        badge: 'Music & Laughter',
        title: 'Women Singing & Laughing!',
        subtitle: 'Blue-roofed lakeside gazebo overlooking the water',
        stamp: '♪ MUSIC ♪',
        sections: [
          { label: 'Where', value: 'Inside the wooden gazebo on stilts over the resort pond' },
          { label: 'Program', value: 'Songs, Christmas carols, antakshari, clapping & joyful laughter' }
        ],
        note: 'Everyone is welcome to join the afternoon chorus by the lake!'
      },
      tea: {
        badge: 'Evening Tea & Picnic',
        title: 'Family Picnic & Evening Tea',
        subtitle: 'Fresh masala chai, snacks & plum cake on the lawn',
        stamp: '4:45 PM',
        sections: [
          { label: 'Lunch & Snacks', value: 'Full family picnic feast followed by hot masala chai & evening snacks' },
          { label: 'Moment', value: 'Gathering together around the lawn & cottages as evening settles' }
        ],
        note: 'Warm tea cups ready for everyone after boating and cricket!'
      },
      resort: {
        badge: 'Resort Grounds',
        title: 'Jalchabi Eco Resort Cottages',
        subtitle: 'Gorerdanga, Haroa, North 24 Parganas (Pin 743425)',
        stamp: 'RESORT',
        sections: [
          { label: 'Facilities', value: 'Stone & brick cottages, thatched huts, jacuzzi pool, lotus ponds & paved walkways' },
          { label: 'Distance', value: 'Approx. 1 hour pleasant drive from Kolkata / Newtown' }
        ],
        note: 'Click GPS Map in the top bar for turn-by-turn directions!'
      }
    };

    const customUploadedImages = {};
    const MOODBOARD_CARDS = [
      {
        id: 'resort_aerial',
        category: 'Resort',
        title: 'Jalchabi Resort Lawns & Lotus Ponds',
        time: 'JALCHABI ECO RESORT',
        imageUrl: 'https://jalchabiresort.com/img/Jalchabi-2.jpg',
        desc: 'Aerial view of manicured green lawns, grey cobblestone walkways, lotus ponds, terracotta cottages, and wide surrounding lakes.'
      },
      {
        id: 'resort_gazebo',
        category: 'Singing',
        title: 'Blue Gazebo & Women Singing',
        time: '2:30 PM • LAKESIDE',
        imageUrl: 'https://img.pikbest.com/backgrounds/20250316/two-women-and-one-man-singing-by-the-river-at-hello-spring-with-picnic-_11599608.jpg!bw800',
        desc: 'Our blue-roofed wooden gazebo over the pond where women gather to sing melodies, play antakshari, and laugh together.'
      },
      {
        id: 'resort_park',
        category: 'Kids Park',
        title: 'Cottages & Children’s Park',
        time: '12:00 PM – 4:30 PM',
        imageUrl: 'https://jalchabiresort.com/img/Gallery/Gallery-10.jpg',
        desc: 'Stone cottages with terracotta roofs, shaded thatched huts, swings, merry-go-round, and orange spiral slide for children.'
      },
      {
        id: 'boating',
        category: 'Boating and Jacuzzi Pool',
        title: 'Boating and Jacuzzi Pool',
        time: '1:00 PM – 4:30 PM',
        imageUrl: 'https://tse4.mm.bing.net/th/id/OIP.Yg-UCa2fkwqA6V3Rb_N8iAHaFj?r=0&rs=1&pid=ImgDetMain&o=7&rm=3',
        desc: 'Enjoying peaceful boat moments and the soothing jacuzzi pool at Jalchabi makes the day effortlessly relaxing'
      },
      {
        id: 'family',
        category: 'Family',
        title: 'Family enjoying together over a perfect lunch',
        time: 'ALL DAY • GREEN LAWN',
        imageUrl: 'https://static.vecteezy.com/system/resources/previews/071/062/036/large_2x/family-picnic-in-a-lush-green-park-enjoying-outdoor-meal-together-free-photo.jpg',
        desc: 'Generations strolling the paved paths, relaxing under thatched huts, taking photos, and celebrating Christmas Day together with perfect delicious meals.'
      },
      {
        id: 'children',
        category: 'Kids Park',
        title: 'Children Playing in the Park',
        time: 'ALL AFTERNOON',
        imageUrl: 'https://static.vecteezy.com/system/resources/thumbnails/046/009/523/small_2x/childrens-day-outdoor-picnic-photo.jpeg',
        desc: 'Kids climbing the orange spiral slide, swinging high, spinning on the merry-go-round, and playing ball on the green grass.'
      },
      {
        id: 'cricket',
        category: 'Cricket',
        title: 'Men Playing Cricket',
        time: '1:30 PM • OPEN LAWN',
        imageUrl: 'https://content.api.news/v3/images/bin/878b71edff17d3b86ffb1175148a2070',
        desc: 'Friendly winter afternoon cricket match on the sunny green lawn—fast deliveries, big sixes, wooden stumps, and cheerful sidelines.'
      },
      {
        id: 'tea',
        category: 'Evening Tea',
        title: 'Evening Having Tea & Feast',
        time: '4:45 PM • LAWN PICNIC',
        imageUrl: 'https://tse3.mm.bing.net/th/id/OIP.UDFBASvai669oh_Uu2k8tQHaHa?r=0&rs=1&pid=ImgDetMain&o=7&rm=3',
        desc: 'Steaming masala chai, Darjeeling tea, crispy evening snacks, and Christmas plum cake shared with the whole family.'
      }
    ];

    // ------------------------------------------------------------------
    // WEB AUDIO SOUND EFFECTS
    // ------------------------------------------------------------------
    let soundEnabled = true;
    let audioCtx = null;

    function playChime(freq = 880) {
      if (!soundEnabled) return;
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!audioCtx) audioCtx = new AC();
      if (audioCtx.state === 'suspended') audioCtx.resume().catch(() => {});

      const now = audioCtx.currentTime;
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, now);
      osc.frequency.exponentialRampToValueAtTime(freq * 1.25, now + 0.14);
      gain.gain.setValueAtTime(0.001, now);
      gain.gain.exponentialRampToValueAtTime(0.1, now + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.65);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(now);
      osc.stop(now + 0.7);
    }

    function playChord(notes) {
      notes.forEach((n, i) => setTimeout(() => playChime(n), i * 85));
    }

    // ------------------------------------------------------------------
    // PROCEDURAL FALLBACK ARTWORK & DAYTIME TEXTURES
    // ------------------------------------------------------------------
    function createFallbackArtURL(id) {
      const c = document.createElement('canvas');
      c.width = 520; c.height = 400;
      const ctx = c.getContext('2d');

      if (id === 'resort_aerial' || id === 'family') {
        ctx.fillStyle = '#87cefa'; ctx.fillRect(0, 0, 520, 120);
        ctx.fillStyle = '#3b9c48'; ctx.fillRect(0, 120, 520, 280);
        ctx.fillStyle = '#9ca6ad';
        ctx.beginPath(); ctx.moveTo(70, 400); ctx.lineTo(190, 140); ctx.lineTo(240, 140); ctx.lineTo(140, 400); ctx.fill();
        ctx.beginPath(); ctx.moveTo(390, 400); ctx.lineTo(310, 140); ctx.lineTo(350, 140); ctx.lineTo(460, 400); ctx.fill();
        ctx.fillStyle = '#255a5e'; ctx.fillRect(215, 220, 75, 165);
        ctx.fillStyle = '#e05834';
        ctx.beginPath(); ctx.moveTo(190, 145); ctx.lineTo(260, 95); ctx.lineTo(330, 145); ctx.closePath(); ctx.fill();
        ctx.fillStyle = '#e8d7aa'; ctx.fillRect(205, 145, 110, 55);
      } else if (id === 'resort_gazebo' || id === 'boating') {
        ctx.fillStyle = '#99d6f5'; ctx.fillRect(0, 0, 520, 200);
        ctx.fillStyle = '#287a8c'; ctx.fillRect(0, 200, 520, 200);
        ctx.fillStyle = '#5c3b20'; ctx.fillRect(75, 175, 105, 55);
        ctx.fillStyle = '#1b64c2';
        ctx.beginPath(); ctx.moveTo(55, 175); ctx.lineTo(127, 118); ctx.lineTo(200, 175); ctx.closePath(); ctx.fill();
        ctx.fillStyle = '#e86a24';
        ctx.beginPath(); ctx.moveTo(290, 275); ctx.lineTo(410, 275); ctx.lineTo(390, 305); ctx.lineTo(310, 305); ctx.closePath(); ctx.fill();
      } else if (id === 'resort_park' || id === 'children') {
        ctx.fillStyle = '#6da7de'; ctx.fillRect(0, 0, 520, 185);
        ctx.fillStyle = '#4ea848'; ctx.fillRect(0, 185, 520, 215);
        ctx.fillStyle = '#9ca6ad';
        ctx.beginPath(); ctx.moveTo(120, 400); ctx.lineTo(210, 185); ctx.lineTo(255, 185); ctx.lineTo(220, 400); ctx.fill();
        ctx.fillStyle = '#73797d'; ctx.fillRect(280, 175, 220, 140);
        ctx.fillStyle = '#e05a36';
        ctx.beginPath(); ctx.moveTo(255, 180); ctx.lineTo(390, 105); ctx.lineTo(510, 180); ctx.closePath(); ctx.fill();
        ctx.fillStyle = '#e86a24'; ctx.fillRect(65, 215, 60, 80);
      } else if (id === 'cricket') {
        ctx.fillStyle = '#8ad0f5'; ctx.fillRect(0, 0, 520, 210);
        ctx.fillStyle = '#3b9c48'; ctx.fillRect(0, 210, 520, 190);
        ctx.fillStyle = '#d8bf8c'; ctx.fillRect(195, 235, 130, 150);
        ctx.strokeStyle = '#6b4220'; ctx.lineWidth = 6;
        [246, 260, 274].forEach(x => { ctx.beginPath(); ctx.moveTo(x, 275); ctx.lineTo(x, 345); ctx.stroke(); });
        ctx.fillStyle = '#c92a34'; ctx.beginPath(); ctx.arc(345, 250, 16, 0, Math.PI * 2); ctx.fill();
      } else {
        const bg = ctx.createLinearGradient(0, 0, 0, 400);
        bg.addColorStop(0, '#f5b971'); bg.addColorStop(0.55, '#4ea848'); bg.addColorStop(1, '#3b2416');
        ctx.fillStyle = bg; ctx.fillRect(0, 0, 520, 400);
        ctx.fillStyle = '#4e2c18'; ctx.fillRect(0, 280, 520, 120);
        ctx.fillStyle = '#a81c24'; ctx.beginPath(); ctx.arc(170, 240, 52, 0, Math.PI * 2); ctx.fill();
        [300, 395].forEach(cx => {
          ctx.fillStyle = '#faf4e8'; ctx.beginPath(); ctx.roundRect(cx - 28, 225, 56, 52, [6, 6, 22, 22]); ctx.fill();
        });
      }
      return c.toDataURL('image/png');
    }

    function createTartanTexture() {
      const c = document.createElement('canvas'); c.width = 512; c.height = 512;
      const ctx = c.getContext('2d');
      ctx.fillStyle = '#991b22'; ctx.fillRect(0, 0, 512, 512);
      [[40,48,'rgba(18,46,32,0.82)'],[140,16,'rgba(250,244,232,0.85)'],[210,58,'rgba(18,46,32,0.82)'],[320,12,'rgba(226,188,91,0.78)']].forEach(([o,w,col]) => {
        ctx.fillStyle = col; ctx.fillRect(o,0,w,512); ctx.fillRect(0,o,512,w);
      });
      const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.wrapT = THREE.RepeatWrapping; t.repeat.set(2,2); t.colorSpace = THREE.SRGBColorSpace;
      return t;
    }

    function createGiftWrapTexture() {
      const c = document.createElement('canvas'); c.width = 512; c.height = 512;
      const ctx = c.getContext('2d');
      ctx.fillStyle = '#a81c24'; ctx.fillRect(0,0,512,512);
      ctx.fillStyle = 'rgba(243,216,140,0.45)';
      for (let x=32; x<512; x+=64) for (let y=32; y<512; y+=64) { ctx.beginPath(); ctx.arc(x,y,4,0,Math.PI*2); ctx.fill(); }
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
      return t;
    }

    function createWickerTexture() {
      const c = document.createElement('canvas'); c.width = 256; c.height = 256;
      const ctx = c.getContext('2d');
      ctx.fillStyle = '#a87442'; ctx.fillRect(0,0,256,256);
      for (let y=0; y<256; y+=16) for (let x=0; x<256; x+=32) {
        const off = (y/16)%2===0 ? 0 : 16;
        ctx.fillStyle = '#c48d56'; ctx.fillRect((x+off)%256, y+2, 26, 12);
      }
      const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace;
      return t;
    }

    function createLawnTexture() {
      const c = document.createElement('canvas'); c.width = 512; c.height = 512;
      const ctx = c.getContext('2d');
      ctx.fillStyle = '#479c4b';
      ctx.fillRect(0, 0, 512, 512);
      for (let i = 0; i < 4500; i++) {
        ctx.fillStyle = i % 2 === 0 ? 'rgba(85, 175, 82, 0.35)' : 'rgba(42, 118, 48, 0.32)';
        ctx.fillRect(Math.random() * 512, Math.random() * 512, 3, 6);
      }
      const t = new THREE.CanvasTexture(c);
      t.wrapS = THREE.RepeatWrapping;
      t.wrapT = THREE.RepeatWrapping;
      t.repeat.set(16, 16);
      t.colorSpace = THREE.SRGBColorSpace;
      return t;
    }

    // ------------------------------------------------------------------
    // 3D ARTICULATED HUMAN FIGURE BUILDER (SUNNY PICNIC ATTIRE)
    // ------------------------------------------------------------------
    function createPersonFigure({
      scale = 1,
      skin = '#d9a47c',
      shirt = '#c92a34',
      pants = '#25394d',
      hair = '#241812',
      capColor = null,
      dupattaColor = null,
      skirt = false
    }) {
      const root = new THREE.Group();
      root.scale.setScalar(scale);

      const skinMat = new THREE.MeshStandardMaterial({ color: skin, roughness: 0.65 });
      const shirtMat = new THREE.MeshStandardMaterial({ color: shirt, roughness: 0.72 });
      const pantsMat = new THREE.MeshStandardMaterial({ color: pants, roughness: 0.85 });
      const hairMat = new THREE.MeshStandardMaterial({ color: hair, roughness: 0.8 });

      const leftLeg = new THREE.Group(); leftLeg.position.set(-0.11, 0.58, 0);
      const rightLeg = new THREE.Group(); rightLeg.position.set(0.11, 0.58, 0);
      const legGeo = new THREE.CylinderGeometry(0.065, 0.055, 0.54, 10);
      const lLegMesh = new THREE.Mesh(legGeo, pantsMat); lLegMesh.position.y = -0.27; lLegMesh.castShadow = true;
      const rLegMesh = new THREE.Mesh(legGeo, pantsMat); rLegMesh.position.y = -0.27; rLegMesh.castShadow = true;
      const shoeMat = new THREE.MeshStandardMaterial({ color: '#f5f2eb' });
      const lShoe = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.08, 0.19), shoeMat); lShoe.position.set(0, -0.54, 0.03);
      const rShoe = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.08, 0.19), shoeMat); rShoe.position.set(0, -0.54, 0.03);
      leftLeg.add(lLegMesh, lShoe);
      rightLeg.add(rLegMesh, rShoe);
      root.add(leftLeg, rightLeg);

      const torsoGroup = new THREE.Group();
      torsoGroup.position.set(0, 0.58, 0);
      const torsoMesh = new THREE.Mesh(
        new THREE.CylinderGeometry(0.19, skirt ? 0.28 : 0.21, 0.56, 12),
        shirtMat
      );
      torsoMesh.position.y = 0.28; torsoMesh.castShadow = true;
      torsoGroup.add(torsoMesh);

      if (dupattaColor) {
        const scarf = new THREE.Mesh(
          new THREE.TorusGeometry(0.2, 0.048, 8, 18),
          new THREE.MeshStandardMaterial({ color: dupattaColor, roughness: 0.8 })
        );
        scarf.position.y = 0.54; scarf.rotation.x = Math.PI / 2;
        torsoGroup.add(scarf);
      }

      const headGroup = new THREE.Group();
      headGroup.position.set(0, 0.68, 0);
      const head = new THREE.Mesh(new THREE.SphereGeometry(0.17, 16, 16), skinMat);
      head.castShadow = true;
      const hairCap = new THREE.Mesh(new THREE.SphereGeometry(0.175, 16, 12, 0, Math.PI * 2, 0, Math.PI * 0.58), hairMat);
      hairCap.rotation.x = -0.25;
      const eyeMat = new THREE.MeshStandardMaterial({ color: '#141414' });
      const e1 = new THREE.Mesh(new THREE.SphereGeometry(0.02, 8, 8), eyeMat); e1.position.set(-0.055, 0.02, 0.155);
      const e2 = e1.clone(); e2.position.x = 0.055;
      const smile = new THREE.Mesh(new THREE.TorusGeometry(0.045, 0.012, 6, 12, Math.PI), new THREE.MeshStandardMaterial({ color: '#a81c24' }));
      smile.position.set(0, -0.045, 0.152); smile.rotation.z = Math.PI;
      headGroup.add(head, hairCap, e1, e2, smile);

      if (capColor) {
        const cap = new THREE.Mesh(new THREE.SphereGeometry(0.18, 14, 10, 0, Math.PI * 2, 0, Math.PI * 0.5), new THREE.MeshStandardMaterial({ color: capColor }));
        cap.position.y = 0.04;
        const visor = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.03, 0.16), new THREE.MeshStandardMaterial({ color: capColor }));
        visor.position.set(0, 0.05, 0.16);
        headGroup.add(cap, visor);
      }
      torsoGroup.add(headGroup);

      const leftArm = new THREE.Group(); leftArm.position.set(-0.23, 0.52, 0);
      const rightArm = new THREE.Group(); rightArm.position.set(0.23, 0.52, 0);
      const armGeo = new THREE.CylinderGeometry(0.048, 0.04, 0.44, 10);
      const lArmMesh = new THREE.Mesh(armGeo, shirtMat); lArmMesh.position.y = -0.2; lArmMesh.castShadow = true;
      const rArmMesh = new THREE.Mesh(armGeo, shirtMat); rArmMesh.position.y = -0.2; rArmMesh.castShadow = true;
      const lHand = new THREE.Mesh(new THREE.SphereGeometry(0.048, 10, 10), skinMat); lHand.position.y = -0.43;
      const rHand = new THREE.Mesh(new THREE.SphereGeometry(0.048, 10, 10), skinMat); rHand.position.y = -0.43;
      leftArm.add(lArmMesh, lHand);
      rightArm.add(rArmMesh, rHand);
      torsoGroup.add(leftArm, rightArm);

      root.add(torsoGroup);
      root.userData.rig = { torsoGroup, headGroup, leftArm, rightArm, leftLeg, rightLeg };
      return root;
    }

    function createMusicNoteMesh(color = '#ffd97d') {
      const g = new THREE.Group();
      const mat = new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.65 });
      const head = new THREE.Mesh(new THREE.SphereGeometry(0.08, 10, 10), mat);
      const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.28, 6), mat);
      stem.position.set(0.06, 0.14, 0);
      const flag = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.05, 0.02), mat);
      flag.position.set(0.11, 0.26, 0); flag.rotation.z = -0.25;
      g.add(head, stem, flag);
      return g;
    }

    function createPalmTree(scale = 1) {
      const g = new THREE.Group();
      g.scale.setScalar(scale);
      const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.16, 2.2, 8), new THREE.MeshStandardMaterial({ color: '#6b4728', roughness: 0.9 }));
      trunk.position.y = 1.1; trunk.castShadow = true;
      g.add(trunk);
      const leafMat = new THREE.MeshStandardMaterial({ color: '#2b8234', roughness: 0.75 });
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        const frond = new THREE.Mesh(new THREE.ConeGeometry(0.28, 1.5, 5), leafMat);
        frond.position.set(Math.cos(a) * 0.55, 2.25, Math.sin(a) * 0.55);
        frond.rotation.z = -Math.cos(a) * 1.1;
        frond.rotation.x = Math.sin(a) * 1.1;
        frond.castShadow = true;
        g.add(frond);
      }
      return g;
    }

    // ------------------------------------------------------------------
    // THREE.JS BROAD-DAYLIGHT JALCHABI ECO RESORT WORLD
    // ------------------------------------------------------------------
    const container = document.getElementById('canvas-container');
    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#87cefa');
    scene.fog = new THREE.Fog('#b8e4fc', 24, 65);

    const camera = new THREE.PerspectiveCamera(46, window.innerWidth / window.innerHeight, 0.1, 160);
    camera.position.set(0, 8.2, 18.5);

    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    container.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.055;
    controls.rotateSpeed = 0.75;
    controls.enablePan = false;
    controls.enableZoom = false;
    controls.minDistance = 4.0;
    controls.maxDistance = 28;
    controls.minPolarAngle = 0.2;
    controls.maxPolarAngle = Math.PI / 2 - 0.05;
    controls.target.set(0, 1.4, 0);

    let activeTween = null;
    controls.addEventListener('start', () => {
      if (activeTween) activeTween.kill();
    });

    // Bright Broad Daylight Lighting + Sun + Floating White Clouds
    scene.add(new THREE.HemisphereLight('#d4f0ff', '#458a48', 1.15));
    const sunLight = new THREE.DirectionalLight('#fff4d9', 1.85);
    sunLight.position.set(16, 24, 12);
    sunLight.castShadow = true;
    sunLight.shadow.mapSize.set(2048, 2048);
    sunLight.shadow.camera.left = -22;
    sunLight.shadow.camera.right = 22;
    sunLight.shadow.camera.top = 22;
    sunLight.shadow.camera.bottom = -22;
    scene.add(sunLight);

    const sunDisc = new THREE.Mesh(
      new THREE.SphereGeometry(2.2, 20, 20),
      new THREE.MeshBasicMaterial({ color: '#fff3a8' })
    );
    sunDisc.position.set(26, 26, -24);
    scene.add(sunDisc);

    // Fluffy Daytime Clouds
    const clouds = [];
    const cloudMat = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.95 });
    for (let i = 0; i < 8; i++) {
      const cGroup = new THREE.Group();
      const angle = (i / 8) * Math.PI * 2;
      cGroup.position.set(Math.cos(angle) * 24, 13 + (i % 3) * 2, Math.sin(angle) * 24);
      [[0,0,0,1.6], [1.3,-0.2,0.2,1.2], [-1.3,-0.2,-0.1,1.25], [0.5,0.5,0,1.1]].forEach(([x,y,z,r]) => {
        const puff = new THREE.Mesh(new THREE.SphereGeometry(r, 12, 12), cloudMat);
        puff.position.set(x, y, z);
        cGroup.add(puff);
      });
      scene.add(cGroup);
      clouds.push(cGroup);
    }

    // Lush Green Lawn Terrain
    const lawnGeo = new THREE.PlaneGeometry(75, 75, 48, 48);
    lawnGeo.rotateX(-Math.PI / 2);
    const lawn = new THREE.Mesh(lawnGeo, new THREE.MeshStandardMaterial({ map: createLawnTexture(), roughness: 0.88 }));
    lawn.receiveShadow = true;
    scene.add(lawn);

    // Grey Cobblestone Resort Walkways
    const walkwayMat = new THREE.MeshStandardMaterial({ color: '#a0a8b0', roughness: 0.85 });
    const path1 = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.04, 18), walkwayMat);
    path1.position.set(-0.4, 0.025, 2.2); path1.rotation.y = 0.25; path1.receiveShadow = true;
    const path2 = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.04, 14), walkwayMat);
    path2.position.set(3.2, 0.025, -4.5); path2.rotation.y = -0.45; path2.receiveShadow = true;
    scene.add(path1, path2);

    // Rectangular Lotus / Lily Pond in Lawn
    const lotusPondBorder = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.16, 4.6), new THREE.MeshStandardMaterial({ color: '#b5b8ba' }));
    lotusPondBorder.position.set(0.6, 0.08, 4.6); lotusPondBorder.rotation.y = 0.25;
    const lotusWater = new THREE.Mesh(new THREE.PlaneGeometry(1.85, 4.15), new THREE.MeshStandardMaterial({ color: '#215c5a', roughness: 0.15, metalness: 0.4 }));
    lotusWater.rotation.x = -Math.PI / 2; lotusWater.rotation.z = -0.25;
    lotusWater.position.set(0.6, 0.17, 4.6);
    scene.add(lotusPondBorder, lotusWater);

    // Palm & Garden Trees around the resort perimeter
    for (let i = 0; i < 20; i++) {
      const a = (i / 20) * Math.PI * 2;
      const r = 16.5 + (i % 3) * 2.2;
      if (Math.cos(a) < -0.25 && Math.sin(a) < 0.2) continue;
      const palm = createPalmTree(0.95 + (i % 3) * 0.22);
      palm.position.set(Math.cos(a) * r, 0, Math.sin(a) * r);
      scene.add(palm);
    }

    const clickableRoots = [];

    // ------------------------------------------------------------------
    // EXPANSIVE LAKE & INTERACTIVE 3D BOATING
    // ------------------------------------------------------------------
    const lakeWater = new THREE.Mesh(
      new THREE.CircleGeometry(10.5, 48),
      new THREE.MeshStandardMaterial({ color: '#2385a6', roughness: 0.12, metalness: 0.45 })
    );
    lakeWater.rotation.x = -Math.PI / 2;
    lakeWater.position.set(-10.5, 0.05, -6.5);
    lakeWater.receiveShadow = true;
    scene.add(lakeWater);

    const railMat = new THREE.MeshStandardMaterial({ color: '#70a83b', roughness: 0.7 });
    for (let i = 0; i < 9; i++) {
      const a = -0.7 + i * 0.22;
      const px = -10.5 + Math.cos(a) * 10.6;
      const pz = -6.5 + Math.sin(a) * 10.6;
      const post = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.65, 6), railMat);
      post.position.set(px, 0.32, pz);
      scene.add(post);
    }

    function createBoatWithPassengers(hullColor = '#e86a24') {
      const boat = new THREE.Group();
      boat.userData = { interactType: 'boating' };

      const hull = new THREE.Mesh(
        new THREE.BoxGeometry(1.15, 0.38, 2.25),
        new THREE.MeshStandardMaterial({ color: hullColor, roughness: 0.4 })
      );
      hull.position.y = 0.2; hull.castShadow = true;
      const trim = new THREE.Mesh(new THREE.BoxGeometry(1.22, 0.08, 2.3), new THREE.MeshStandardMaterial({ color: '#faf4e8' }));
      trim.position.y = 0.4;
      const canopy = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.06, 1.3), new THREE.MeshStandardMaterial({ color: '#1b64c2' }));
      canopy.position.y = 1.25;
      [[-0.5, -0.55], [0.5, -0.55], [-0.5, 0.55], [0.5, 0.55]].forEach(([px, pz]) => {
        const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.85, 6), new THREE.MeshStandardMaterial({ color: '#e0e0e0' }));
        pole.position.set(px, 0.82, pz);
        boat.add(pole);
      });

      const p1 = createPersonFigure({ scale: 0.72, shirt: '#f3d88c', pants: '#1a3a2b' });
      p1.position.set(-0.22, 0.05, 0.15);
      const p2 = createPersonFigure({ scale: 0.7, shirt: '#c92a34', pants: '#233447', skirt: true });
      p2.position.set(0.24, 0.05, -0.2);

      boat.add(hull, trim, canopy, p1, p2);
      return boat;
    }

    const boat1 = createBoatWithPassengers('#e86a24');
    const boat2 = createBoatWithPassengers('#1ea3b8');
    scene.add(boat1, boat2);
    clickableRoots.push(boat1, boat2);
    let boatBoostTimer = 0;

    // ------------------------------------------------------------------
    // JALCHABI RESORT ARCHITECTURE & BUBBLING JACUZZI POOL
    // ------------------------------------------------------------------
    const gazebo = new THREE.Group();
    gazebo.position.set(-7.2, 0, -5.2);
    gazebo.userData = { interactType: 'women' };
    const deck = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.16, 3.2), new THREE.MeshStandardMaterial({ color: '#6b4326' }));
    deck.position.y = 0.72; deck.castShadow = true; deck.receiveShadow = true;
    gazebo.add(deck);
    [[-1.35,-1.35],[1.35,-1.35],[-1.35,1.35],[1.35,1.35]].forEach(([px, pz]) => {
      const stilt = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 2.6, 8), new THREE.MeshStandardMaterial({ color: '#7a4d2c' }));
      stilt.position.set(px, 1.3, pz); stilt.castShadow = true;
      gazebo.add(stilt);
    });
    const gazeboRoof = new THREE.Mesh(
      new THREE.ConeGeometry(2.7, 1.2, 4),
      new THREE.MeshStandardMaterial({ color: '#1b64c2', roughness: 0.4, metalness: 0.2 })
    );
    gazeboRoof.position.y = 3.15; gazeboRoof.rotation.y = Math.PI / 4; gazeboRoof.castShadow = true;
    gazebo.add(gazeboRoof);
    scene.add(gazebo);
    clickableRoots.push(gazebo);

    const cottage1 = new THREE.Group();
    cottage1.position.set(7.6, 0, -7.2);
    cottage1.rotation.y = -0.45;
    cottage1.userData = { interactType: 'resort' };
    const c1Wall = new THREE.Mesh(new THREE.BoxGeometry(4.0, 2.2, 3.0), new THREE.MeshStandardMaterial({ color: '#757d82', roughness: 0.85 }));
    c1Wall.position.y = 1.1; c1Wall.castShadow = true;
    const c1Roof = new THREE.Mesh(new THREE.ConeGeometry(3.15, 1.3, 4), new THREE.MeshStandardMaterial({ color: '#e05834', roughness: 0.55 }));
    c1Roof.position.y = 2.8; c1Roof.rotation.y = Math.PI / 4; c1Roof.castShadow = true;
    const c1Rail = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.55, 0.1), new THREE.MeshStandardMaterial({ color: '#1b64c2' }));
    c1Rail.position.set(0, 0.45, 1.55);
    cottage1.add(c1Wall, c1Roof, c1Rail);
    scene.add(cottage1);
    clickableRoots.push(cottage1);

    // Bubbling 3D Jacuzzi Pool next to the cottages
    const jacuzzi = new THREE.Group();
    jacuzzi.position.set(8.2, 0, -3.5);
    jacuzzi.userData = { interactType: 'boating' };
    const jRim = new THREE.Mesh(new THREE.CylinderGeometry(1.55, 1.65, 0.42, 24), new THREE.MeshStandardMaterial({ color: '#e8e0cf', roughness: 0.5 }));
    jRim.position.y = 0.21; jRim.castShadow = true;
    const jWater = new THREE.Mesh(new THREE.CircleGeometry(1.38, 24), new THREE.MeshStandardMaterial({ color: '#39b8d4', roughness: 0.1, metalness: 0.35 }));
    jWater.rotation.x = -Math.PI / 2; jWater.position.y = 0.43;
    jacuzzi.add(jRim, jWater);
    const jacuzziBubbles = [];
    const bubbleMat = new THREE.MeshStandardMaterial({ color: '#ffffff', transparent: true, opacity: 0.75 });
    for (let i = 0; i < 8; i++) {
      const b = new THREE.Mesh(new THREE.SphereGeometry(0.07, 8, 8), bubbleMat);
      b.userData = { a: (i / 8) * Math.PI * 2, r: 0.4 + (i % 3) * 0.28, offset: i * 0.4 };
      jacuzzi.add(b);
      jacuzziBubbles.push(b);
    }
    scene.add(jacuzzi);
    clickableRoots.push(jacuzzi);

    const cottage2 = new THREE.Group();
    cottage2.position.set(-1.5, 0, -9.8);
    cottage2.userData = { interactType: 'resort' };
    const c2Wall = new THREE.Mesh(new THREE.BoxGeometry(3.4, 2.8, 2.8), new THREE.MeshStandardMaterial({ color: '#e6cf9c', roughness: 0.8 }));
    c2Wall.position.y = 1.4; c2Wall.castShadow = true;
    const c2Roof = new THREE.Mesh(new THREE.ConeGeometry(2.8, 1.15, 4), new THREE.MeshStandardMaterial({ color: '#1d9153', roughness: 0.55 }));
    c2Roof.position.y = 3.35; c2Roof.rotation.y = Math.PI / 4; c2Roof.castShadow = true;
    cottage2.add(c2Wall, c2Roof);
    scene.add(cottage2);
    clickableRoots.push(cottage2);

    [[-6.8, 1.8], [-8.6, 3.6]].forEach(([hx, hz]) => {
      const hut = new THREE.Group();
      hut.position.set(hx, 0, hz);
      hut.userData = { interactType: 'resort' };
      [[-0.75,-0.75],[0.75,-0.75],[-0.75,0.75],[0.75,0.75]].forEach(([px, pz]) => {
        const p = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.065, 1.8, 8), new THREE.MeshStandardMaterial({ color: '#59371e' }));
        p.position.set(px, 0.9, pz); hut.add(p);
      });
      const thatch = new THREE.Mesh(new THREE.ConeGeometry(1.65, 1.05, 12), new THREE.MeshStandardMaterial({ color: '#c49d62', roughness: 0.95 }));
      thatch.position.y = 2.25; thatch.castShadow = true;
      hut.add(thatch);
      scene.add(hut);
      clickableRoots.push(hut);
    });

    // ------------------------------------------------------------------
    // CHILDREN'S PARK: SLIDE, SWING, MERRY-GO-ROUND & KIDS PLAYING
    // ------------------------------------------------------------------
    const park = new THREE.Group();
    park.position.set(-4.6, 0, 5.6);
    park.rotation.y = 0.45;
    park.userData = { interactType: 'children' };

    const slideTower = new THREE.Mesh(new THREE.BoxGeometry(0.9, 1.5, 0.9), new THREE.MeshStandardMaterial({ color: '#e86a24', roughness: 0.45 }));
    slideTower.position.set(0, 0.75, 0); slideTower.castShadow = true;
    const canopy = new THREE.Mesh(new THREE.ConeGeometry(0.78, 0.55, 8), new THREE.MeshStandardMaterial({ color: '#1b64c2' }));
    canopy.position.set(0, 1.95, 0);
    const chute = new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.12, 1.75), new THREE.MeshStandardMaterial({ color: '#f0712b' }));
    chute.position.set(0, 0.72, 1.05); chute.rotation.x = 0.62; chute.castShadow = true;

    const swL = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.85, 8), new THREE.MeshStandardMaterial({ color: '#e2bc5b' }));
    swL.position.set(1.5, 0.9, 0);
    const swR = swL.clone(); swR.position.x = 2.7;
    const swTop = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.35, 8), new THREE.MeshStandardMaterial({ color: '#e2bc5b' }));
    swTop.position.set(2.1, 1.8, 0); swTop.rotation.z = Math.PI / 2;
    const swSeat = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.06, 0.25), new THREE.MeshStandardMaterial({ color: '#c92a34' }));
    swSeat.position.set(2.1, 0.55, 0);

    const merryGoRound = new THREE.Group();
    merryGoRound.position.set(-1.9, 0.18, 0.8);
    const mgrBase = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.95, 0.1, 16), new THREE.MeshStandardMaterial({ color: '#2980b9' }));
    const mgrPost = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.75, 10), new THREE.MeshStandardMaterial({ color: '#f1c40f' }));
    mgrPost.position.y = 0.4;
    const mgrHandle = new THREE.Mesh(new THREE.TorusGeometry(0.65, 0.04, 8, 18), new THREE.MeshStandardMaterial({ color: '#e74c3c' }));
    mgrHandle.rotation.x = Math.PI / 2; mgrHandle.position.y = 0.7;
    merryGoRound.add(mgrBase, mgrPost, mgrHandle);

    park.add(slideTower, canopy, chute, swL, swR, swTop, swSeat, merryGoRound);
    scene.add(park);
    clickableRoots.push(park);

    const childrenGroup = new THREE.Group();
    childrenGroup.userData = { interactType: 'children' };

    const kid1 = createPersonFigure({ scale: 0.72, shirt: '#e63946', pants: '#1d3557', capColor: '#f4a261', skin: '#d89c74' });
    kid1.position.set(-2.9, 0, 4.1); kid1.rotation.y = 1.25;

    const kid2 = createPersonFigure({ scale: 0.7, shirt: '#1b64c2', pants: '#2b2d42', capColor: '#e63946', skin: '#e0ac84' });
    kid2.position.set(-0.7, 0, 4.9); kid2.rotation.y = -1.8;

    const kid3 = createPersonFigure({ scale: 0.68, shirt: '#f4a261', pants: '#2a9d8f', skirt: true, skin: '#d0946a' });
    kid3.position.set(-2.1, 0, 3.2); kid3.rotation.y = 0.35;

    const playBall = new THREE.Mesh(
      new THREE.SphereGeometry(0.14, 14, 14),
      new THREE.MeshStandardMaterial({ color: '#ff595e', roughness: 0.4 })
    );
    playBall.castShadow = true;

    childrenGroup.add(kid1, kid2, kid3, playBall);
    scene.add(childrenGroup);
    clickableRoots.push(childrenGroup);
    let kidsCheerTimer = 0;

    // ------------------------------------------------------------------
    // MEN PLAYING CRICKET ON THE SUNNY LAWN
    // ------------------------------------------------------------------
    const cricketGroup = new THREE.Group();
    cricketGroup.userData = { interactType: 'cricket' };

    const pitch = new THREE.Mesh(new THREE.BoxGeometry(1.35, 0.03, 5.2), new THREE.MeshStandardMaterial({ color: '#d4bc89', roughness: 0.9 }));
    pitch.position.set(4.8, 0.03, -1.6); pitch.receiveShadow = true;
    cricketGroup.add(pitch);

    [-3.7, 0.6].forEach(zPos => {
      [-0.12, 0, 0.12].forEach(sx => {
        const stump = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.68, 8), new THREE.MeshStandardMaterial({ color: '#e8c486' }));
        stump.position.set(4.8 + sx, 0.35, zPos); stump.castShadow = true;
        cricketGroup.add(stump);
      });
    });

    const batsman = createPersonFigure({ scale: 1.0, shirt: '#faf4e8', pants: '#233447', capColor: '#1b64c2', skin: '#c98d63' });
    batsman.position.set(4.55, 0, -3.25); batsman.rotation.y = 0.18;
    const batMesh = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.72, 0.045), new THREE.MeshStandardMaterial({ color: '#d49e58' }));
    batMesh.position.set(0, -0.35, 0.16); batMesh.rotation.x = 0.4;
    batsman.userData.rig.rightArm.add(batMesh);

    const bowler = createPersonFigure({ scale: 1.02, shirt: '#1a3a2b', pants: '#f0ece1', skin: '#c5875e' });
    bowler.position.set(4.85, 0, 1.3); bowler.rotation.y = Math.PI;

    const keeper = createPersonFigure({ scale: 0.98, shirt: '#a81c24', pants: '#233447', capColor: '#a81c24', skin: '#d49870' });
    keeper.position.set(4.8, 0, -4.45); keeper.rotation.y = 0;

    const cricketBall = new THREE.Mesh(new THREE.SphereGeometry(0.065, 12, 12), new THREE.MeshStandardMaterial({ color: '#c92a34', roughness: 0.35 }));
    cricketBall.castShadow = true;

    cricketGroup.add(batsman, bowler, keeper, cricketBall);
    scene.add(cricketGroup);
    clickableRoots.push(cricketGroup);
    let sixerBoost = 0;

    // ------------------------------------------------------------------
    // WOMEN SINGING & LAUGHING AT THE LAKESIDE GAZEBO
    // ------------------------------------------------------------------
    const womenGroup = new THREE.Group();
    womenGroup.userData = { interactType: 'women' };

    const woman1 = createPersonFigure({ scale: 0.95, shirt: '#c92a34', pants: '#7a1017', dupattaColor: '#f3d88c', skirt: true, skin: '#d89d75' });
    woman1.position.set(-7.5, 0.8, -5.4); woman1.rotation.y = 0.65;

    const woman2 = createPersonFigure({ scale: 0.94, shirt: '#1a8553', pants: '#12291e', dupattaColor: '#c92a34', skirt: true, skin: '#e0ab86' });
    woman2.position.set(-6.55, 0.8, -4.95); woman2.rotation.y = -0.35;

    const woman3 = createPersonFigure({ scale: 0.93, shirt: '#e89024', pants: '#8a4c1d', dupattaColor: '#faf4e8', skirt: true, skin: '#cf916a' });
    woman3.position.set(-7.1, 0.8, -4.45); woman3.rotation.y = -2.4;

    const musicNotes = [];
    const noteColors = ['#f3d88c', '#ff5964', '#ffffff', '#1b64c2', '#ffd166', '#ff7582'];
    for (let i = 0; i < 6; i++) {
      const n = createMusicNoteMesh(noteColors[i]);
      n.userData = { offset: i * 1.1, baseX: -7.1 + (i % 3 - 1) * 0.55, baseZ: -5.0 + ((i % 2) - 0.5) * 0.45 };
      womenGroup.add(n);
      musicNotes.push(n);
    }

    womenGroup.add(woman1, woman2, woman3);
    scene.add(womenGroup);
    clickableRoots.push(womenGroup);
    let musicBoostTimer = 0;

    // ------------------------------------------------------------------
    // FAMILY PICNIC MAT, EVENING TEA, CHRISTMAS TREE & GIFT BOX
    // ------------------------------------------------------------------
    const teaGroup = new THREE.Group();
    teaGroup.position.set(-2.6, 0, 1.4);
    teaGroup.userData = { interactType: 'tea' };

    const blanket = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.045, 2.8), new THREE.MeshStandardMaterial({ map: createTartanTexture(), roughness: 0.92 }));
    blanket.position.y = 0.04; blanket.rotation.y = 0.25; blanket.receiveShadow = true;
    teaGroup.add(blanket);

    const basket = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.48, 0.6), new THREE.MeshStandardMaterial({ map: createWickerTexture() }));
    basket.position.set(-0.75, 0.28, -0.45); basket.castShadow = true;
    teaGroup.add(basket);

    const tray = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.05, 24), new THREE.MeshStandardMaterial({ color: '#7b4e2b' }));
    tray.position.set(0.35, 0.08, 0.2);
    const teapot = new THREE.Mesh(new THREE.SphereGeometry(0.16, 14, 14), new THREE.MeshStandardMaterial({ color: '#a81c24', roughness: 0.35 }));
    teapot.position.set(0.35, 0.24, 0.2);
    const teaSteam = new THREE.Mesh(new THREE.SphereGeometry(0.08, 8, 8), new THREE.MeshStandardMaterial({ color: '#ffffff', transparent: true, opacity: 0.45 }));
    teaSteam.position.set(0.35, 0.52, 0.2);
    teaGroup.add(tray, teapot, teaSteam);

    const fam1 = createPersonFigure({ scale: 0.95, shirt: '#24503b', pants: '#222831', dupattaColor: '#faf4e8', skin: '#d89b72' });
    fam1.position.set(-0.4, 0, 0.9); fam1.rotation.y = 2.6;
    const fam2 = createPersonFigure({ scale: 0.94, shirt: '#c92a34', pants: '#2c221e', dupattaColor: '#e2bc5b', skirt: true, skin: '#c88e66' });
    fam2.position.set(1.05, 0, 0.75); fam2.rotation.y = -2.2;
    const cupInHand = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.05, 0.12, 10), new THREE.MeshStandardMaterial({ color: '#faf4e8' }));
    cupInHand.position.set(0, -0.44, 0.06);
    fam1.userData.rig.rightArm.add(cupInHand);
    fam1.userData.rig.rightArm.rotation.x = -0.9;
    fam2.userData.rig.leftArm.rotation.x = -0.75;

    teaGroup.add(fam1, fam2);
    scene.add(teaGroup);
    clickableRoots.push(teaGroup);

    const mainTree = new THREE.Group();
    mainTree.position.set(0, 0, -1.6);
    const mTrunk = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.34, 1.1, 12), new THREE.MeshStandardMaterial({ color: '#5c381f' }));
    mTrunk.position.y = 0.55; mainTree.add(mTrunk);
    [[1.5,1.85,1.75,'#195e3a'],[2.55,1.48,1.6,'#1f7045'],[3.45,1.1,1.45,'#24804f'],[4.25,0.72,1.2,'#29915a']].forEach(([y,r,h,col]) => {
      const tier = new THREE.Mesh(new THREE.ConeGeometry(r,h,16), new THREE.MeshStandardMaterial({ color: col, roughness: 0.78 }));
      tier.position.y = y; tier.castShadow = true; mainTree.add(tier);
    });
    const starMesh = new THREE.Mesh(new THREE.OctahedronGeometry(0.34, 0), new THREE.MeshStandardMaterial({ color: '#ffd966', emissive: '#ffbf2e', emissiveIntensity: 0.75, metalness: 0.6 }));
    starMesh.position.y = 5.05; starMesh.userData = { interactType: 'gift' };
    mainTree.add(starMesh); clickableRoots.push(starMesh);

    const ornamentNotes = [523.25, 587.33, 659.25, 783.99, 880, 1046.5];
    const ornamentCols = ['#c92a34', '#f3d88c', '#ffffff', '#a81c24'];
    for (let i = 0; i < 16; i++) {
      const t = (i + 0.5) / 16, y = 1.05 + t * 3.2, r = (1 - t) * 1.65 + 0.22, a = i * 2.1;
      const orn = new THREE.Mesh(new THREE.SphereGeometry(0.11, 16, 16), new THREE.MeshStandardMaterial({ color: ornamentCols[i % 4], metalness: 0.8, roughness: 0.18 }));
      orn.position.set(Math.cos(a) * r, y, Math.sin(a) * r);
      orn.userData = { interactType: 'ornament', note: ornamentNotes[i % ornamentNotes.length] };
      mainTree.add(orn); clickableRoots.push(orn);
    }
    scene.add(mainTree);

    let giftOpen = false;
    const giftGroup = new THREE.Group();
    giftGroup.position.set(1.9, 0.5, 3.2);
    giftGroup.userData = { interactType: 'giftBox' };
    const wrapTex = createGiftWrapTexture();
    const boxBase = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.96, 1.1), new THREE.MeshStandardMaterial({ map: wrapTex }));
    boxBase.castShadow = true; giftGroup.add(boxBase);
    const goldMat = new THREE.MeshStandardMaterial({ color: '#f3d88c', metalness: 0.42, roughness: 0.25 });
    giftGroup.add(new THREE.Mesh(new THREE.BoxGeometry(1.13, 0.97, 0.18), goldMat), new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.97, 1.13), goldMat));
    const lidGroup = new THREE.Group(); lidGroup.position.set(0, 0.56, 0);
    const lidMesh = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.22, 1.2), new THREE.MeshStandardMaterial({ map: wrapTex }));
    const bow1 = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.05, 10, 20), goldMat); bow1.position.set(-0.18, 0.22, 0); bow1.rotation.z = 0.45;
    const bow2 = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.05, 10, 20), goldMat); bow2.position.set(0.18, 0.22, 0); bow2.rotation.z = -0.45;
    lidGroup.add(lidMesh, bow1, bow2);
    giftGroup.add(lidGroup);
    const inviteSlab = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.6, 0.04), new THREE.MeshStandardMaterial({ color: '#faf4e8' }));
    inviteSlab.position.set(0, 1.05, 0); inviteSlab.scale.set(0.01, 0.01, 0.01);
    giftGroup.add(inviteSlab);
    scene.add(giftGroup); clickableRoots.push(giftGroup);

    // ------------------------------------------------------------------
    // INTERACTIVE RAYCASTING FOR 3D OBJECTS & FIGURES (TOUCH + MOUSE)
    // ------------------------------------------------------------------
    const raycaster = new THREE.Raycaster();
    const pointer = new THREE.Vector2();
    let pointerDownPos = { x: 0, y: 0 };

    renderer.domElement.addEventListener('pointerdown', (e) => {
      pointerDownPos = { x: e.clientX, y: e.clientY };
    });

    renderer.domElement.addEventListener('pointerup', (e) => {
      if (Math.hypot(e.clientX - pointerDownPos.x, e.clientY - pointerDownPos.y) > 10) return;

      pointer.x = (e.clientX / window.innerWidth) * 2 - 1;
      pointer.y = -(e.clientY / window.innerHeight) * 2 + 1;
      raycaster.setFromCamera(pointer, camera);
      const hits = raycaster.intersectObjects(clickableRoots, true);
      if (!hits.length) return;

      let obj = hits[0].object;
      while (obj && !obj.userData?.interactType) obj = obj.parent;
      if (!obj) return;

      const t = obj.userData.interactType;
      if (t === 'ornament') {
        playChime(obj.userData.note);
        gsap.fromTo(obj.scale, { x: 1.45, y: 1.45, z: 1.45 }, { x: 1, y: 1, z: 1, duration: 0.45 });
      } else if (t === 'giftBox') {
        toggleGiftBox();
      } else if (t === 'boating') {
        boatBoostTimer = 2.6;
        playChord([440, 554.37, 659.25]);
        openDetailModal('boating');
      } else if (t === 'children') {
        kidsCheerTimer = 2.2;
        playChord([659.25, 783.99, 1046.5]);
        openDetailModal('children');
      } else if (t === 'cricket') {
        triggerSixer();
        openDetailModal('cricket');
      } else if (t === 'women') {
        musicBoostTimer = 2.5;
        playChord([523.25, 659.25, 783.99, 987.77]);
        openDetailModal('women');
      } else {
        playChime(783.99);
        openDetailModal(t);
      }
    });

    function triggerSixer() {
      sixerBoost = 2.2;
      playChord([587.33, 739.99, 880, 1174.66]);
      if (window.confetti) {
        window.confetti({ particleCount: 55, spread: 60, origin: { y: 0.6 }, colors: ['#a81c24', '#faf4e8', '#e2bc5b'] });
      }
    }

    function toggleGiftBox() {
      playChord([523.25, 659.25, 783.99, 1046.5]);
      giftOpen = !giftOpen;
      if (giftOpen) {
        gsap.to(lidGroup.position, { y: 1.05, z: -0.58, duration: 0.8, ease: 'back.out(1.6)' });
        gsap.to(lidGroup.rotation, { x: -0.75, duration: 0.8 });
        gsap.to(inviteSlab.scale, { x: 1, y: 1, z: 1, duration: 0.7, delay: 0.15, ease: 'back.out(1.7)' });
        setTimeout(() => openDetailModal('gift'), 750);
      } else {
        gsap.to(lidGroup.position, { y: 0.56, z: 0, duration: 0.55 });
        gsap.to(lidGroup.rotation, { x: 0, duration: 0.55 });
        gsap.to(inviteSlab.scale, { x: 0.01, y: 0.01, z: 0.01, duration: 0.35 });
      }
    }

    // ------------------------------------------------------------------
    // CAMERA STORYLINE & QUICK ZONE JUMPS
    // ------------------------------------------------------------------
    let activeChapter = 0;
    let orbitMode = 'story';
    let wheelLock = false;

    function flyCamera(camPos, tgtPos) {
      if (activeTween) activeTween.kill();
      activeTween = gsap.timeline()
        .to(camera.position, { x: camPos[0], y: camPos[1], z: camPos[2], duration: 1.45, ease: 'power3.inOut' }, 0)
        .to(controls.target, { x: tgtPos[0], y: tgtPos[1], z: tgtPos[2], duration: 1.45, ease: 'power3.inOut', onUpdate: () => controls.update() }, 0);
    }

    const qzWrap = document.getElementById('quick-zones');
    QUICK_ZONES.forEach(z => {
      const b = document.createElement('button');
      b.textContent = z.label;
      b.className = 'shrink-0 px-3 py-1 rounded-full bg-pine-950/80 hover:bg-crimson-600 text-cream-100 text-[11px] font-semibold border border-white/25 backdrop-blur-md transition-all';
      b.onclick = () => flyCamera(z.cam, z.tgt);
      qzWrap.appendChild(b);
    });

    const dotsWrap = document.getElementById('chapter-dots');
    CHAPTERS.forEach((c) => {
      const btn = document.createElement('button');
      btn.className = 'w-2.5 h-2.5 sm:w-3 sm:h-3 rounded-full transition-all';
      btn.title = c.headline;
      btn.onclick = () => goToChapter(c.id);
      dotsWrap.appendChild(btn);
    });

    function goToChapter(idx) {
      activeChapter = Math.max(0, Math.min(CHAPTERS.length - 1, idx));
      const ch = CHAPTERS[activeChapter];
      flyCamera(ch.cameraPos, ch.targetPos);

      document.getElementById('chap-tag').textContent = ch.tag;
      document.getElementById('chap-title').textContent = ch.headline;
      document.getElementById('chap-sub').textContent = ch.subtext;
      document.getElementById('btn-prev').disabled = activeChapter === 0;
      document.getElementById('btn-next').disabled = activeChapter === CHAPTERS.length - 1;

      const ctaWrap = document.getElementById('chap-cta-wrap');
      ctaWrap.innerHTML = '';
      if (ch.cta) {
        const b = document.createElement('button');
        b.className = 'px-3.5 py-1.5 sm:py-2 rounded-xl bg-crimson-600 hover:bg-crimson-700 text-cream-50 text-xs font-semibold shadow-sm';
        b.textContent = ch.cta.label;
        b.onclick = () => {
          if (ch.cta.action === 'gift') toggleGiftBox();
          if (ch.cta.action === 'cricket') triggerSixer();
          if (ch.cta.action === 'rsvp') openRSVP();
        };
        ctaWrap.appendChild(b);
      } else {
        const s = document.createElement('span');
        s.className = 'text-[11px] font-medium text-pine-700 italic';
        s.textContent = ch.hint;
        ctaWrap.appendChild(s);
      }

      [...dotsWrap.children].forEach((dot, i) => {
        dot.className = i === activeChapter
          ? 'w-2.5 h-2.5 sm:w-3 sm:h-3 rounded-full bg-gold-400 scale-125 ring-4 ring-gold-400/35 transition-all'
          : 'w-2.5 h-2.5 sm:w-3 sm:h-3 rounded-full bg-white/60 hover:bg-white transition-all';
      });
    }

    document.getElementById('btn-prev').onclick = () => goToChapter(activeChapter - 1);
    document.getElementById('btn-next').onclick = () => goToChapter(activeChapter + 1);

    document.getElementById('btn-orbit-mode').onclick = (e) => {
      orbitMode = orbitMode === 'story' ? 'free' : 'story';
      controls.enableZoom = orbitMode === 'free';
      e.target.textContent = orbitMode === 'free' ? '360° Free Zoom' : 'Story Scroll';
      e.target.className = orbitMode === 'free'
        ? 'shrink-0 px-3 py-1.5 sm:px-3.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-semibold bg-gold-400 text-pine-950 border border-gold-300 shadow-md'
        : 'shrink-0 px-3 py-1.5 sm:px-3.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-semibold bg-pine-950/80 text-cream-100 border border-white/20 backdrop-blur-md';
    };

    function zoomBy(delta) {
      const dir = camera.position.clone().sub(controls.target).normalize();
      const next = Math.min(26, Math.max(4.0, camera.position.distanceTo(controls.target) + delta));
      const dest = controls.target.clone().add(dir.multiplyScalar(next));
      gsap.to(camera.position, { x: dest.x, y: dest.y, z: dest.z, duration: 0.45 });
    }
    document.getElementById('btn-zoom-in').onclick = () => zoomBy(-2.2);
    document.getElementById('btn-zoom-out').onclick = () => zoomBy(2.2);

    function toggleSoundUI() {
      soundEnabled = !soundEnabled;
      const txt = soundEnabled ? 'Sound: ON' : 'Sound: OFF';
      document.getElementById('btn-sound').textContent = txt;
      document.getElementById('btn-sound-mobile').textContent = txt;
    }
    document.getElementById('btn-sound').onclick = toggleSoundUI;
    document.getElementById('btn-sound-mobile').onclick = toggleSoundUI;

    window.addEventListener('wheel', (e) => {
      if (orbitMode === 'free' || wheelLock || Math.abs(e.deltaY) < 18) return;
      if (!document.getElementById('detail-modal').classList.contains('hidden')) return;
      if (!document.getElementById('moodboard-modal').classList.contains('hidden')) return;
      if (!document.getElementById('gps-modal').classList.contains('hidden')) return;
      if (!document.getElementById('rsvp-modal').classList.contains('hidden')) return;
      wheelLock = true;
      goToChapter(activeChapter + (e.deltaY > 0 ? 1 : -1));
      setTimeout(() => (wheelLock = false), 900);
    }, { passive: true });

    // ------------------------------------------------------------------
    // MODALS: DETAILS, MOODBOARD, GPS MAP & PYTHON RSVP
    // ------------------------------------------------------------------
    const detailModal = document.getElementById('detail-modal');
    const detailCard = document.getElementById('detail-card');
    detailModal.onclick = (e) => { if (e.target === detailModal) detailModal.classList.add('hidden'); };

    function openDetailModal(key) {
      const info = OBJECT_DETAILS[key];
      if (!info) return;
      detailCard.innerHTML = `
        <div class="absolute -top-3 right-6 w-14 h-14 sm:w-16 sm:h-16 rounded-full bg-crimson-600 text-gold-300 border-2 border-gold-300/70 shadow-lg flex items-center justify-center text-center rotate-6 text-[9px] font-bold px-1">${info.stamp}</div>
        <button id="close-detail" class="absolute top-4 right-4 px-2.5 py-1 rounded-full bg-pine-900/10 hover:bg-pine-900/20 font-bold text-sm">✕</button>
        <p class="text-xs font-bold uppercase tracking-[0.2em] text-crimson-600">${info.badge}</p>
        <h3 class="font-display text-2xl sm:text-3xl font-bold text-pine-950 mt-1">${info.title}</h3>
        <p class="font-hand text-lg sm:text-xl text-pine-700 font-bold">${info.subtitle}</p>
        <div class="mt-4 space-y-2.5">
          ${info.sections.map(s => `
            <div class="p-3 rounded-xl bg-white/85 border border-pine-900/10">
              <p class="text-[11px] font-bold uppercase text-crimson-600">${s.label}</p>
              <p class="text-sm font-medium text-pine-950">${s.value}</p>
            </div>
          `).join('')}
        </div>
        <p class="mt-4 text-xs italic text-pine-800 bg-gold-300/25 px-3.5 py-2.5 rounded-xl">"${info.note}"</p>
        <div class="mt-5 flex flex-wrap justify-end gap-2">
          <button id="detail-gps-btn" class="px-4 py-2.5 rounded-xl bg-emerald-700 hover:bg-emerald-600 text-cream-50 text-xs font-bold shadow">GPS Map</button>
          <button id="detail-rsvp-btn" class="px-5 py-2.5 rounded-xl bg-crimson-600 hover:bg-crimson-700 text-cream-50 text-xs font-bold shadow-md">RSVP for Jalchabi →</button>
        </div>
      `;
      detailModal.classList.remove('hidden');
      document.getElementById('close-detail').onclick = () => detailModal.classList.add('hidden');
      document.getElementById('detail-gps-btn').onclick = () => { detailModal.classList.add('hidden'); openGPS(); };
      document.getElementById('detail-rsvp-btn').onclick = () => { detailModal.classList.add('hidden'); openRSVP(); };
    }

    // Moodboard (Preserving all your image URLs & fixing Boating and Jacuzzi Pool tab)
    const moodModal = document.getElementById('moodboard-modal');
    document.getElementById('btn-moodboard').onclick = openMoodboard;
    document.getElementById('close-moodboard').onclick = () => moodModal.classList.add('hidden');
    moodModal.onclick = (e) => { if (e.target === moodModal) moodModal.classList.add('hidden'); };

    document.getElementById('upload-resort-photos').addEventListener('change', (e) => {
      const files = Array.from(e.target.files || []).slice(0, 3);
      if (files[0]) {
        const u0 = URL.createObjectURL(files[0]);
        customUploadedImages['resort_gazebo'] = u0;
        customUploadedImages['boating'] = u0;
      }
      if (files[1]) {
        const u1 = URL.createObjectURL(files[1]);
        customUploadedImages['resort_aerial'] = u1;
        customUploadedImages['family'] = u1;
      }
      if (files[2]) {
        const u2 = URL.createObjectURL(files[2]);
        customUploadedImages['resort_park'] = u2;
        customUploadedImages['children'] = u2;
      }
      renderMoodboard();
    });

    let moodTab = 'All';
    function openMoodboard() {
      renderMoodboard();
      moodModal.classList.remove('hidden');
    }

    function renderMoodboard() {
      const tabs = ['All', 'Resort', 'Boating and Jacuzzi Pool', 'Family', 'Singing', 'Kids Park', 'Cricket', 'Evening Tea'];
      const tabWrap = document.getElementById('moodboard-tabs');
      tabWrap.innerHTML = '';
      tabs.forEach(t => {
        const b = document.createElement('button');
        b.textContent = t;
        b.className = t === moodTab
          ? 'px-3.5 py-1.5 rounded-full text-xs font-bold bg-crimson-600 text-cream-50 shadow-sm'
          : 'px-3.5 py-1.5 rounded-full text-xs font-bold bg-pine-900/10 text-pine-900 hover:bg-pine-900/20';
        b.onclick = () => { moodTab = t; renderMoodboard(); };
        tabWrap.appendChild(b);
      });

      const grid = document.getElementById('moodboard-grid');
      const items = moodTab === 'All' ? MOODBOARD_CARDS : MOODBOARD_CARDS.filter(p => p.category === moodTab);
      grid.innerHTML = items.map(p => {
        const fb = createFallbackArtURL(p.id);
        const src = customUploadedImages[p.id] || p.imageUrl || fb;
        return `
          <div class="bg-white rounded-2xl overflow-hidden shadow-lg border border-pine-900/10">
            <img src="${src}" referrerpolicy="no-referrer" onerror="this.onerror=null;this.src='${fb}';" class="w-full h-52 object-cover" />
            <div class="p-4">
              <p class="text-[10px] font-bold uppercase tracking-widest text-crimson-600">${p.category} • ${p.time}</p>
              <h3 class="font-display text-2xl font-bold text-pine-950 mt-0.5">${p.title}</h3>
              <p class="text-xs text-pine-800/90 mt-1.5 leading-relaxed">${p.desc}</p>
            </div>
          </div>
        `;
      }).join('');
    }

    // GPS Map Modal
    const gpsModal = document.getElementById('gps-modal');
    function openGPS() { gpsModal.classList.remove('hidden'); }
    document.getElementById('btn-gps-map').onclick = openGPS;
    document.getElementById('close-gps').onclick = () => gpsModal.classList.add('hidden');
    gpsModal.onclick = (e) => { if (e.target === gpsModal) gpsModal.classList.add('hidden'); };

    document.getElementById('btn-copy-address').onclick = (e) => {
      const addr = 'Jalchabi Eco Resort, Jhanjha Biswaspara, Gorerdanga, Haroa, North 24 Parganas, West Bengal 743425';
      navigator.clipboard?.writeText(addr).catch(() => {});
      e.target.textContent = 'Address Copied!';
      setTimeout(() => (e.target.textContent = 'Copy Address'), 1800);
    };

    // RSVP Modal
    const rsvpModal = document.getElementById('rsvp-modal');
    const rsvpBody = document.getElementById('rsvp-body');
    document.getElementById('btn-rsvp').onclick = openRSVP;
    document.getElementById('close-rsvp').onclick = () => rsvpModal.classList.add('hidden');
    rsvpModal.onclick = (e) => { if (e.target === rsvpModal) rsvpModal.classList.add('hidden'); };

    async function refreshRSVPCount() {
      try {
        const res = await fetch('/api/rsvp');
        const data = await res.json();
        const confirmed = data.rsvps.filter(r => r.status === 'in').length;
        if (confirmed > 0) document.getElementById('rsvp-badge').textContent = `(${confirmed})`;
      } catch {}
    }

    function openRSVP() {
      renderRSVPForm();
      rsvpModal.classList.remove('hidden');
    }

    function renderRSVPForm() {
      rsvpBody.innerHTML = `
        <div class="space-y-3.5">
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div class="sm:col-span-2">
              <label class="block text-[11px] font-bold uppercase text-pine-800 mb-1">Family / Guest Name</label>
              <input id="rsvp-name" type="text" placeholder="e.g. Chatterjee Family" class="w-full px-3.5 py-2.5 rounded-xl bg-white border border-pine-900/20 text-sm text-pine-950" />
            </div>
            <div>
              <label class="block text-[11px] font-bold uppercase text-pine-800 mb-1">Members</label>
              <select id="rsvp-guests" class="w-full px-3 py-2.5 rounded-xl bg-white border border-pine-900/20 text-sm text-pine-950">
                <option value="1">1 Guest</option>
                <option value="2">2 Guests</option>
                <option value="3">3 Guests</option>
                <option value="4+">4+ Family</option>
              </select>
            </div>
          </div>
          <div>
            <label class="block text-[11px] font-bold uppercase text-pine-800 mb-1">Cricket / Boating / Tea Note</label>
            <input id="rsvp-note" type="text" placeholder="Playing cricket, boating, evening chai..." class="w-full px-3.5 py-2.5 rounded-xl bg-white border border-pine-900/20 text-sm text-pine-950" />
          </div>
          <div class="pt-2 grid grid-cols-1 sm:grid-cols-2 gap-3">
            <button id="btn-im-in" class="py-3.5 px-5 rounded-2xl bg-crimson-600 hover:bg-crimson-700 text-cream-50 font-bold text-sm shadow-lg border border-gold-300/60">I'M IN!</button>
            <button id="btn-let-check" class="py-3.5 px-5 rounded-2xl bg-pine-900/10 hover:bg-pine-900/20 text-pine-950 font-bold text-sm border border-pine-900/20">LET ME CHECK!</button>
          </div>
        </div>
      `;
      document.getElementById('btn-im-in').onclick = () => submitRSVP('in');
      document.getElementById('btn-let-check').onclick = () => submitRSVP('check');
    }

    async function submitRSVP(status) {
      const name = document.getElementById('rsvp-name').value.trim() || 'Festive Family';
      const guests = document.getElementById('rsvp-guests').value;
      const note = document.getElementById('rsvp-note').value.trim();

      await fetch('/api/rsvp', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, guests, note, status })
      });
      refreshRSVPCount();

      if (status === 'in') {
        playChord([659.25, 783.99, 987.77, 1318.51]);
        if (window.confetti) window.confetti({ particleCount: 95, spread: 75, origin: { y: 0.65 }, colors: ['#a81c24', '#1a3a2b', '#faf4e8', '#e2bc5b'] });
        rsvpBody.innerHTML = `<div class="p-6 rounded-2xl bg-pine-900 text-cream-50 text-center border border-gold-300/50"><h3 class="font-display text-2xl font-bold text-gold-300">Hurray, ${name}! You're In!</h3><p class="text-xs text-cream-200 mt-2">Confirmed for 25th December 2026 at Jalchabi Eco Resort.</p></div>`;
      } else {
        rsvpBody.innerHTML = `<div class="p-6 rounded-2xl bg-white/85 text-pine-950 text-center border border-pine-900/15"><h3 class="font-display text-2xl font-bold">No Rush, ${name}!</h3><p class="text-xs text-pine-800 mt-2">Tentative spot saved—confirm whenever you are ready!</p></div>`;
      }
    }

    // ------------------------------------------------------------------
    // BROAD DAYLIGHT 3D ANIMATION LOOP
    // ------------------------------------------------------------------
    const clock = new THREE.Clock();
    function animate() {
      requestAnimationFrame(animate);
      const delta = clock.getDelta();
      const t = clock.elapsedTime;

      clouds.forEach((c, idx) => {
        c.position.x += delta * (0.35 + (idx % 3) * 0.1);
        if (c.position.x > 32) c.position.x = -32;
      });

      if (boatBoostTimer > 0) boatBoostTimer -= delta;
      const bSpeed = boatBoostTimer > 0 ? 0.55 : 0.24;
      const ba1 = t * bSpeed;
      boat1.position.set(-11.2 + Math.cos(ba1) * 4.2, 0.06 + Math.sin(t * 2.5) * 0.03, -6.8 + Math.sin(ba1) * 4.2);
      boat1.rotation.y = -ba1;

      const ba2 = -t * bSpeed * 0.8 + 2.2;
      boat2.position.set(-11.5 + Math.cos(ba2) * 5.6, 0.06 + Math.cos(t * 2.3) * 0.03, -7.2 + Math.sin(ba2) * 5.6);
      boat2.rotation.y = -ba2 + Math.PI;

      jacuzziBubbles.forEach((b) => {
        const lift = ((t * 0.6 + b.userData.offset) % 0.45);
        b.position.set(Math.cos(b.userData.a) * b.userData.r, 0.44 + lift, Math.sin(b.userData.a) * b.userData.r);
      });

      merryGoRound.rotation.y += delta * 1.4;
      swSeat.position.z = Math.sin(t * 2.6) * 0.45;

      if (kidsCheerTimer > 0) kidsCheerTimer -= delta;
      const pbPhase = (t * 0.7) % 2;
      const arcT = pbPhase < 1 ? pbPhase : pbPhase - 1;
      const bx = pbPhase < 1 ? THREE.MathUtils.lerp(-2.7, -0.8, arcT) : THREE.MathUtils.lerp(-0.8, -2.7, arcT);
      const bz = pbPhase < 1 ? THREE.MathUtils.lerp(4.15, 4.85, arcT) : THREE.MathUtils.lerp(4.85, 4.15, arcT);
      playBall.position.set(bx, 0.8 + Math.sin(arcT * Math.PI) * 1.25, bz);

      kid1.position.y = kidsCheerTimer > 0 ? Math.abs(Math.sin(t * 9)) * 0.35 : Math.abs(Math.sin(t * 4)) * 0.08;
      kid1.userData.rig.rightArm.rotation.x = pbPhase < 0.35 ? -2.2 + pbPhase * 4 : -0.4;
      kid2.position.y = kidsCheerTimer > 0 ? Math.abs(Math.cos(t * 9)) * 0.35 : Math.abs(Math.cos(t * 4)) * 0.08;
      kid2.userData.rig.rightArm.rotation.x = (pbPhase >= 1 && pbPhase < 1.35) ? -2.2 + (pbPhase - 1) * 4 : -0.4;
      kid3.position.y = Math.abs(Math.sin(t * 5.2)) * 0.22;
      kid3.userData.rig.leftArm.rotation.z = 0.4 + Math.sin(t * 6) * 0.4;
      kid3.userData.rig.rightArm.rotation.z = -0.4 - Math.sin(t * 6) * 0.4;

      if (sixerBoost > 0) sixerBoost -= delta;
      const cCycle = (t * 0.85) % 3.2;
      if (cCycle < 1.0) {
        bowler.position.z = 1.5 - cCycle * 0.7;
        bowler.userData.rig.rightArm.rotation.x = -cCycle * Math.PI * 2;
        bowler.userData.rig.leftLeg.rotation.x = Math.sin(cCycle * 14) * 0.5;
        bowler.userData.rig.rightLeg.rotation.x = -Math.sin(cCycle * 14) * 0.5;
        cricketBall.position.set(4.85, 1.1, bowler.position.z - 0.2);
        batsman.userData.rig.rightArm.rotation.x = -0.4;
      } else if (cCycle < 2.0) {
        const p = cCycle - 1.0;
        cricketBall.position.set(4.8, 0.2 + Math.abs(Math.sin(p * Math.PI * 1.3)) * 0.7, THREE.MathUtils.lerp(0.6, -3.3, p));
        if (p > 0.75) batsman.userData.rig.rightArm.rotation.x = -1.7;
      } else {
        const p = (cCycle - 2.0) / 1.2;
        batsman.userData.rig.rightArm.rotation.x = THREE.MathUtils.lerp(-1.7, 0.6, Math.min(1, p * 2.5));
        const maxH = sixerBoost > 0 ? 4.2 : 1.65;
        cricketBall.position.set(
          THREE.MathUtils.lerp(4.75, 4.4, p),
          0.4 + Math.sin(p * Math.PI) * maxH,
          THREE.MathUtils.lerp(-3.3, sixerBoost > 0 ? 3.5 : 0.8, p)
        );
      }
      keeper.userData.rig.torsoGroup.position.y = 0.52 + Math.sin(t * 4) * 0.03;

      if (musicBoostTimer > 0) musicBoostTimer -= delta;
      const swaySpeed = musicBoostTimer > 0 ? 4.5 : 2.2;
      woman1.userData.rig.torsoGroup.rotation.z = Math.sin(t * swaySpeed) * 0.08;
      woman1.userData.rig.rightArm.rotation.x = -1.1 + Math.sin(t * swaySpeed) * 0.25;
      woman2.userData.rig.leftArm.rotation.x = -1.1;
      woman2.userData.rig.rightArm.rotation.x = -1.1;
      woman2.userData.rig.leftArm.rotation.y = 0.35 + Math.abs(Math.sin(t * 5.5)) * 0.35;
      woman2.userData.rig.rightArm.rotation.y = -0.35 - Math.abs(Math.sin(t * 5.5)) * 0.35;
      woman3.userData.rig.headGroup.rotation.x = -0.22 + Math.sin(t * 9) * 0.14;
      woman3.userData.rig.torsoGroup.position.y = 0.58 + Math.abs(Math.sin(t * 8)) * 0.035;

      musicNotes.forEach((n) => {
        const lift = ((t * (musicBoostTimer > 0 ? 1.4 : 0.75) + n.userData.offset) % 2.4);
        n.position.set(n.userData.baseX + Math.sin(t * 2 + n.userData.offset) * 0.22, 2.05 + lift, n.userData.baseZ);
        n.rotation.y = t * 1.6;
      });

      teaSteam.position.y = 0.44 + ((t * 0.3) % 0.45);
      teaSteam.material.opacity = 0.5 - ((t * 0.5) % 0.48);
      fam1.userData.rig.headGroup.rotation.y = Math.sin(t * 1.5) * 0.2;
      fam2.userData.rig.headGroup.rotation.y = Math.cos(t * 1.4) * 0.2;

      starMesh.rotation.y = t * 0.7;
      starMesh.position.y = 5.05 + Math.sin(t * 2) * 0.04;

      if (!giftOpen) {
        giftGroup.position.y = 0.5 + Math.sin(t * 2.2) * 0.04;
      } else {
        inviteSlab.position.y = 1.05 + Math.sin(t * 2.4) * 0.05;
        inviteSlab.rotation.y = Math.sin(t * 0.8) * 0.16;
      }

      controls.update();
      renderer.render(scene, camera);
    }

    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });

    goToChapter(0);
    refreshRSVPCount();
    animate();
  </script>
</body>
</html>
"""


def load_rsvps():
    if not os.path.exists(RSVP_FILE):
        return []
    try:
        with open(RSVP_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def save_rsvp(entry):
    rsvps = load_rsvps()
    rsvps.append(entry)
    with open(RSVP_FILE, "w", encoding="utf-8") as f:
        json.dump(rsvps, f, indent=2)
    return rsvps


class ChristmasInviteHandler(BaseHTTPRequestHandler):
    def _send_json(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/rsvp":
            self._send_json(200, {"rsvps": load_rsvps()})
            return

        if self.path == "/manifest.json":
            body = MANIFEST_JSON.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/manifest+json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if self.path.startswith("/images/"):
            stem = self.path.replace("/images/", "").split("?")[0]
            if stem in ("resort1", "resort2", "resort3"):
                filepath = find_resort_image(stem)
                if filepath:
                    mime, _ = mimetypes.guess_type(filepath)
                    with open(filepath, "rb") as f:
                        data = f.read()
                    self.send_response(200)
                    self.send_header("Content-Type", mime or "image/jpeg")
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                    return
            self.send_response(404)
            self.end_headers()
            return

        if self.path == "/" or self.path.startswith("/?"):
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        self.send_response(404)
        self.end_headers()

    def do_POST(self):
        if self.path == "/api/rsvp":
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length).decode("utf-8")
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                self._send_json(400, {"error": "Invalid JSON"})
                return

            entry = {
                "name": str(data.get("name", "Festive Family"))[:80],
                "guests": str(data.get("guests", "1"))[:10],
                "status": "in" if data.get("status") == "in" else "check",
                "note": str(data.get("note", ""))[:200],
                "timestamp": datetime.now().isoformat(timespec="seconds"),
            }
            all_rsvps = save_rsvp(entry)
            self._send_json(201, {"saved": entry, "total": len(all_rsvps)})
            return

        self.send_response(404)
        self.end_headers()

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    local_url = f"http://127.0.0.1:{PORT}"
    wifi_ip = get_local_ip()
    mobile_url = f"http://{wifi_ip}:{PORT}"
    server = ThreadingHTTPServer((HOST, PORT), ChristmasInviteHandler)
    print(f"Desktop URL : {local_url}")
    print(f"Mobile Wi-Fi: {mobile_url}  (open this on your phone on the same Wi-Fi)")
    print("Press Ctrl+C to stop the server.")
    Timer(0.8, lambda: webbrowser.open(local_url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()