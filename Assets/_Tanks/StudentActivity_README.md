# Tank Battle 2026 — AI Tournament Activity

> **Goal:** every student writes their own AI for a tank. We drop all the tanks into one arena. **Last tank standing wins.**

This document is your full guide. Read it once start to finish, then come back to the API reference as you build.

---

## 1. What you are building

You will create a **C# script** that controls one tank. Your script decides every frame:

- Where to **drive**
- What to **aim at**
- When to **start charging** a shot
- When to **release** the shot

You inherit from a base class called `TankAIBase` that handles all the boring physics, pathfinding, and bookkeeping for you. You only write the **strategy**.

When you are done, you save your tank as a Unity **prefab** and submit that prefab. The teacher drops every student's prefab into the `ArenaManager` and runs the tournament.

---

## 2. Project layout (where things live)

```
Assets/_Tanks/
├── Prefabs/Tanks/
│   ├── Tank.prefab                ← base tank (do NOT modify)
│   └── Tank - Medium Variant.prefab
├── Scripts/Tank/
│   ├── TankAIBase.cs              ← the class YOU inherit from
│   ├── TankMovement.cs            ← do not modify
│   ├── TankShooting.cs            ← do not modify
│   ├── TankHealth.cs              ← do not modify
│   └── TankAIExamples/
│       ├── SimpleHunterAI.cs      ← example: aggressive chase-and-shoot
│       └── SniperAI.cs            ← example: cautious long-range
└── Scripts/Tournament/
    ├── ArenaManager.cs            ← teacher-side: runs the tournament
    └── ArenaScoreboard.cs         ← optional UI scoreboard
```

---

## 3. Student step-by-step

### Step 1 — Create your AI script

1. In the Project window, navigate to `Assets/_Tanks/Scripts/Tank/`.
2. Create a folder for your work, e.g. `_StudentAIs/YourName/`.
3. Right-click → `Create → C# Script` and name it something unique, like `AliceTankAI`.
4. Open it and replace its contents with this **starter template**:

```csharp
using UnityEngine;

namespace Tanks.Complete
{
    public class AliceTankAI : TankAIBase
    {
        protected override void OnTankUpdate()
        {
            // YOUR AI GOES HERE.
            // For now, do nothing.
        }
    }
}
```

> **Important:** the class name **must match the file name**, and the class **must inherit from `TankAIBase`**.

### Step 2 — Create your tank prefab

1. In the Project window, open `Assets/_Tanks/Prefabs/Tanks/`.
2. Right-click on `Tank.prefab` → `Create → Prefab Variant`.
3. Rename the variant to `Tank_Alice` (use your own name).
4. **Move it** to your folder `Assets/_Tanks/Scripts/Tank/_StudentAIs/YourName/` (or wherever you like — just keep it with your work).
5. **Double-click** the variant to open it in the Prefab editor.
6. Select the root `Tank` GameObject in the hierarchy.
7. In the Inspector → `Add Component` → search for **your AI class name** (e.g. `AliceTankAI`) → add it.
8. In the new component, fill in:
   - **`m_TankName`** — display name shown in the scoreboard.
   - **`m_AuthorName`** — your name / team name.
   - **`m_TankColor`** — *optional*. Leave it transparent to keep the default; otherwise set an alpha > 0 to pick your own color. (The teacher's arena may override this with a tournament palette.)
9. Save the prefab (Ctrl + S) and exit the Prefab editor.

### Step 3 — Test your tank in a sandbox

Easiest test: open the existing main scene, drop your tank prefab into the scene next to one of the default tanks, and press Play. Your AI should drive around and engage the other tank.

### Step 4 — Submit

Submit **only the two files** below to the teacher:

1. Your `.cs` script (e.g. `AliceTankAI.cs`).
2. Your prefab variant (e.g. `Tank_Alice.prefab`) **and** its `.meta` file.

That's it. The teacher imports them and adds the prefab to the tournament list.

---

## 4. API cheat sheet — everything you can use

All of these are members of `TankAIBase`, so they are available inside your `OnTankUpdate()` method.

### Sensors (read the world)

| Member | Returns | Description |
|---|---|---|
| `MyPosition` | `Vector3` | Your tank's world position. |
| `MyForward` | `Vector3` | Your tank's forward direction (the gun barrel). |
| `MyHealth01` | `float` (0..1) | Your current health as a fraction. |
| `MaxShotDistance` | `float` | How far a fully-charged shot can reach. |
| `IsCharging` | `bool` | Are you currently charging a shot? |
| `CurrentChargeRatio` | `float` (0..1) | Current charge level while charging. |
| `CanShoot` | `bool` | True when cooldown is done and you are not charging. |
| `GetEnemies()` | `List<TankAIBase>` | Every other alive tank. |
| `GetNearestEnemy()` | `TankAIBase` | Closest alive enemy, or `null` if none. |
| `GetWeakestEnemy()` | `TankAIBase` | Enemy with the lowest health. |
| `DistanceTo(target)` | `float` | Flat-plane distance to a `Vector3` or another `TankAIBase`. |
| `HasLineOfSight(point)` | `bool` | True if no NavMesh obstacle between you and that point. |
| `IsAimedAt(point, tol)` | `bool` | True if you are pointing close enough to that point. |
| `EstimateShotLandingPosition(charge)` | `Vector3` | Where a shot at that charge level would land. |

### Actuators (do things)

| Method | What it does |
|---|---|
| `MoveTowards(position)` | Recompute a NavMesh path and start driving there. Safe to call every frame (throttled). |
| `MoveTowards(position, throttle:false)` | Repath immediately, ignoring the throttle. |
| `FleeFrom(dangerPos, distance)` | Move to a point roughly opposite of `dangerPos`. |
| `Stop()` | Stop following the current path. |
| `AimTarget = somePoint` | While stopped, the tank rotates to face this point. Set to `null` to stop aiming. |
| `StartCharging()` | Begin charging a shot (does nothing if on cooldown). |
| `ReleaseShot()` | Fire the shot at the current charge level. Triggers cooldown. |

### Inspector-tunable fields

These show up on your component in the Inspector and you can tweak per prefab:

- `m_TankName`, `m_AuthorName`, `m_TankColor`
- `m_TimeBetweenShots` — minimum seconds between two shots (default 1.5).
- `m_RepathInterval` — how often `MoveTowards` is allowed to recompute a path (default 0.3).

### Lifecycle hooks (optional)

```csharp
protected override void OnTankSpawned()  { /* one-time setup when round starts */ }
protected override void OnTankDestroyed(){ /* cleanup if needed */ }
```

---

## 5. Walk-through example

Read the two example AIs in `Assets/_Tanks/Scripts/Tank/TankAIExamples/`:

- **`SimpleHunterAI`** — chases the nearest enemy and shoots when in range.
- **`SniperAI`** — kites the closest enemy, prefers the weakest target, flees when low on health.

Copy one of them as a starting point and modify the rules.

---

## 6. Strategy ideas to try

- **Target selection.** Always nearest? Always weakest? The one shooting at you?
- **Leading the shot.** Enemies move while your shell is in the air. Can you predict where they'll be?
- **Cover.** If `HasLineOfSight(enemy)` is `false`, maybe stay there and recharge!
- **Health-based behavior.** Flee at low health, aggressive when full.
- **Anti-camping.** If you've been close to the same enemy too long, retreat.
- **Random jitter.** A tiny bit of randomness makes you unpredictable.
- **Power-ups.** The arena may contain power-ups. Path to them when convenient.

---

## 7. Rules (please follow so the tournament is fair)

- ✅ You may only edit **your own AI script** and **your own prefab variant**.
- ❌ Do **not** modify any file under `Assets/_Tanks/Scripts/Tank/` other than your own AI.
  Especially do **not** edit `TankAIBase`, `TankMovement`, `TankShooting`, or `TankHealth`.
- ❌ Do **not** change the tank's `Rigidbody`, collider, mass, or any physical setting in your prefab variant.
- ❌ Do **not** touch other tanks' GameObjects (no `Destroy`, no setting `enabled = false`, no teleporting them).
- ❌ Do **not** spawn extra objects, projectiles, or components from your AI.
- ✅ You **may** tune `m_TimeBetweenShots` and `m_RepathInterval` within reason.
- ✅ You **may** add `[SerializeField]` private fields to your AI for your own tuning.
- Keep your AI cheap — no per-frame `FindObjectsByType`, no huge loops. Use `GetEnemies()` / `GetNearestEnemy()` which are already cheap.

Tanks that break these rules will be disqualified from the tournament.

---

## 8. Teacher setup — running the tournament

> *(This section is for the teacher. Students can ignore.)*

### One-time scene setup

1. Open the scene you want to host the tournament in (e.g. duplicate `Assets/_Tanks/Scenes/Main.unity` and rename it `Arena.unity`).
2. **Remove** the existing `GameManager` GameObject (we use our own runner).
3. Create an empty GameObject called `ArenaManager` and add the **`ArenaManager`** component (`Scripts/Tournament/ArenaManager.cs`).
4. *(Optional)* On the `ArenaManager`, right-click in the Inspector header → **`Auto-Arrange Spawn Points In Circle`**.
   This generates evenly-spaced child Transforms around the manager. Move them by hand if you want them somewhere specific.
5. *(Optional)* For UI:
   - Create a `Canvas` with a large `TextMeshPro - Text (UI)` element for announcements, drag it into `m_AnnouncementText`.
   - Create another `TextMeshPro - Text (UI)` for the live scoreboard, add the `ArenaScoreboard` component to its parent, wire `m_Text`, then drag the `ArenaScoreboard` into `ArenaManager.m_Scoreboard`.
6. *(Optional)* Drag the scene's `CameraRig` (with `CameraControl`) into `ArenaManager.m_CameraControl` so the camera follows the action.

### Per-tournament setup

1. Import every student's `.cs` script and `.prefab` into the project (any folder works).
2. Select the `ArenaManager` GameObject.
3. Drag every student tank prefab into `m_StudentTankPrefabs`.
4. Set `m_RoundsToPlay` (default 5) and timings as desired.
5. Press **Play**. The tournament runs end to end automatically. After all rounds the final leaderboard is shown.

### What the manager guarantees

- Every prefab is **instantiated fresh** every round (no carry-over state).
- Spawn points are **shuffled** per round so no tank gets a permanent positional advantage.
- Each tank is **forced to computer-controlled mode** even if a student left the flag off.
- Tanks that don't have a `TankAIBase` are skipped with a warning (they will not break the run).
- A round has a hard time limit (`m_MaxRoundDuration`) so a stalled match doesn't hang the tournament.

---

## 9. Troubleshooting

**My tank just sits there and does nothing.**
You probably didn't add your AI component to the prefab. Open the prefab variant and check that `YourTankAI` is in the component list on the root.

**The Inspector says "TankAIBase requires a TankMovement / TankShooting / TankHealth component."**
You created the variant from the wrong source. Always start from `Assets/_Tanks/Prefabs/Tanks/Tank.prefab`.

**My tank drives but never shoots.**
You probably forgot to call `ReleaseShot()` after `StartCharging()`. Look at `SimpleHunterAI` for the pattern: charge first, release once the estimated landing position covers the target.

**My tank shoots constantly into the ground.**
You are calling `StartCharging()` and `ReleaseShot()` in the same frame. Charging takes time — release only when `CurrentChargeRatio` is high enough to reach the target.

**My tank spins in circles around the enemy.**
That's the classic "too close to aim" failure mode. Check the `SniperAI` example for a kiting strategy.

**Compile error: "The name 'TankAIBase' does not exist in the current context".**
Make sure your script has `using` and namespace setup like the examples — specifically `namespace Tanks.Complete { ... }`.

---

## 10. Submission checklist

- [ ] My script file compiles with no errors (the bottom-right of Unity has no red text).
- [ ] My script is in the `Tanks.Complete` namespace and inherits from `TankAIBase`.
- [ ] My prefab variant was made from `Assets/_Tanks/Prefabs/Tanks/Tank.prefab`.
- [ ] My AI component is on the **root** of the prefab.
- [ ] `m_TankName` and `m_AuthorName` are filled in.
- [ ] I tested the prefab in a sandbox scene and the tank moves and shoots.
- [ ] I am submitting both the `.cs` file and the `.prefab` (+ its `.meta`).

Good luck — may the smartest tank win!
