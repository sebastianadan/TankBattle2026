# TankBattle2026 — AI Tank Tournament (Classroom Project)

A Unity 6 classroom project where each student builds their **own AI Tank**, drops their prefab into a shared arena, and the tanks battle in a tournament until one survives.

Built on top of the **Unity Learn "Tanks!" tutorial** (https://learn.unity.com/project/tanks-tutorial), with an added tournament framework that lets students focus only on AI behavior.

---

## What you need

| Tool | Version | Notes |
|------|---------|-------|
| **Unity Hub** | latest | https://unity.com/download |
| **Unity Editor** | **6000.3.15f1** | Install via Unity Hub. Same minor version is required — `6000.3.x` is fine but `6000.2.x` or `2023.x` will reimport assets and may break things. |
| **Git** | latest | https://git-scm.com/downloads |
| **Git LFS** | latest | https://git-lfs.com/ — required because art/audio assets are stored in LFS. Run `git lfs install` **once per machine** before cloning. |
| **VS Code** or **Rider** | latest | For editing C# scripts. Visual Studio Community also works. |

---

## Getting the project (students)

```powershell
# 1. One-time per machine
git lfs install

# 2. Clone the repo (replace with your teacher's URL)
git clone https://github.com/<teacher-org>/TankBattle2026.git
cd TankBattle2026

# 3. Open Unity Hub -> Add project from disk -> select this folder
#    Unity will rebuild the Library/ folder the first time (takes 2-5 min).
```

> First-open takes a few minutes. Unity rebuilds the `Library/` cache locally — that folder is intentionally NOT in Git.

---

## Where to start (students)

1. Read [Assets/_Tanks/StudentActivity_README.md](Assets/_Tanks/StudentActivity_README.md) — the full activity guide.
2. Open the slide deck: `Assets/_Tanks/TankBattle2026_StudentDeck.pptx`.
3. Look at the example AIs to see the pattern:
   - [Assets/_Tanks/Scripts/Tank/TankAIExamples/SimpleHunterAI.cs](Assets/_Tanks/Scripts/Tank/TankAIExamples/SimpleHunterAI.cs)
   - [Assets/_Tanks/Scripts/Tank/TankAIExamples/SniperAI.cs](Assets/_Tanks/Scripts/Tank/TankAIExamples/SniperAI.cs)
4. Create your own AI script that inherits from `TankAIBase` (see [Assets/_Tanks/Scripts/Tank/TankAIBase.cs](Assets/_Tanks/Scripts/Tank/TankAIBase.cs) for the full API).
5. Make a **prefab variant** of `CompleteTank` and replace its `TankAI` component with **your** AI script.
6. Submit your prefab + script (see "Submitting your work" below).

---

## Running a quick local test

1. Open the scene `Assets/_Tanks/Scenes/Sandbox.unity` (or create a new empty scene).
2. Add an empty `GameObject` and attach `ArenaManager`.
3. Drag your prefab + a couple of the example prefabs into `Student Tank Prefabs`.
4. Right-click `ArenaManager` in the Inspector → **Auto-Arrange Spawn Points In Circle**.
5. Hit ▶ Play.

---

## Submitting your work

Two options — your teacher will pick one:

### Option A — Pull Request (recommended)
```powershell
git checkout -b student/<your-name>
# put your script under Assets/_Tanks/Scripts/Tank/StudentAIs/<YourName>AI.cs
# put your prefab under Assets/_Tanks/Prefabs/StudentTanks/<YourName>Tank.prefab
git add Assets/_Tanks/Scripts/Tank/StudentAIs/ Assets/_Tanks/Prefabs/StudentTanks/
git commit -m "Add <YourName>Tank"
git push origin student/<your-name>
# Then open a Pull Request on GitHub
```

### Option B — Email / Drop a zip
Zip only these two files and send them to your teacher:
- `Assets/_Tanks/Scripts/Tank/StudentAIs/<YourName>AI.cs`
- `Assets/_Tanks/Prefabs/StudentTanks/<YourName>Tank.prefab`
- (and the `.meta` file next to each one)

---

## Teacher notes

- The full setup recipe is in [Assets/_Tanks/StudentActivity_README.md](Assets/_Tanks/StudentActivity_README.md) under **Teacher Setup**.
- To regenerate the slide deck after edits: `python Assets/_Tanks/build_student_deck.py` (requires `pip install python-pptx`).
- The tournament framework lives in `Assets/_Tanks/Scripts/Tournament/` and `Assets/_Tanks/Scripts/Tank/TankAIBase.cs` — none of the original Unity Learn Tanks scripts were modified.

---

## Project structure (high level)

```
TankBattle2026/
├── Assets/
│   ├── _Tanks/                                  (Unity Learn tutorial content + our additions)
│   │   ├── Scripts/
│   │   │   ├── Tank/
│   │   │   │   ├── TankAIBase.cs                <-- inherit from this
│   │   │   │   └── TankAIExamples/              <-- read these for inspiration
│   │   │   └── Tournament/
│   │   │       ├── ArenaManager.cs              <-- teacher drops on empty GO
│   │   │       └── ArenaScoreboard.cs
│   │   ├── StudentActivity_README.md            <-- the activity guide
│   │   ├── TankBattle2026_StudentDeck.pptx      <-- slides
│   │   └── build_student_deck.py                <-- regenerates the deck
│   └── ...                                       (original Tanks tutorial assets)
├── Packages/
├── ProjectSettings/
├── .gitignore
├── .gitattributes
└── README.md   (this file)
```

---

## Credits

- Base project: [Unity Learn — Tanks!](https://learn.unity.com/project/tanks-tutorial) © Unity Technologies.
- Tournament framework, example AIs, slide deck and activity guide: added for classroom use.
