using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;

namespace Tanks.Complete.Tournament
{
    /// <summary>
    /// Runs a "last tank standing" tournament between any number of student-authored
    /// tank prefabs. Drop this on an empty GameObject in your arena scene, drag the
    /// student prefabs into <see cref="m_StudentTankPrefabs"/>, configure spawn points,
    /// and press Play.
    ///
    /// IMPORTANT: each student prefab must have a component that derives from
    /// <see cref="TankAIBase"/> attached to its root.
    /// </summary>
    public class ArenaManager : MonoBehaviour
    {
        // ---------- Tournament setup ----------

        [Header("Tournament Setup")]
        [Tooltip("Each tank prefab a student submits. Drag prefabs from Project window here.")]
        public List<GameObject> m_StudentTankPrefabs = new List<GameObject>();

        [Tooltip("Optional spawn points. If empty (or fewer than tanks), the manager " +
                 "auto-generates positions in a circle around this GameObject.")]
        public List<Transform> m_SpawnPoints = new List<Transform>();

        [Tooltip("Radius used when auto-generating spawn points around this GameObject.")]
        public float m_AutoSpawnRadius = 25f;

        [Tooltip("If true, spawn points are shuffled at the start of every round.")]
        public bool m_RandomizeSpawnPoints = true;

        [Tooltip("If true, ArenaManager assigns each tank a distinct color from the palette below " +
                 "(overrides the prefab's m_TankColor for the round).")]
        public bool m_AssignArenaColors = true;

        [Tooltip("Color palette used when m_AssignArenaColors is true. Cycles if there are more tanks than colors.")]
        public Color[] m_TankColors = new Color[]
        {
            new Color(0.9f, 0.2f, 0.2f, 1f), // red
            new Color(0.2f, 0.4f, 0.95f, 1f), // blue
            new Color(0.2f, 0.85f, 0.3f, 1f), // green
            new Color(0.95f, 0.85f, 0.2f, 1f), // yellow
            new Color(0.7f, 0.3f, 0.9f, 1f),  // purple
            new Color(0.95f, 0.55f, 0.15f, 1f), // orange
            new Color(0.1f, 0.85f, 0.85f, 1f), // cyan
            new Color(0.95f, 0.45f, 0.7f, 1f),  // pink
            new Color(0.55f, 0.35f, 0.1f, 1f),  // brown
            new Color(0.4f, 0.4f, 0.4f, 1f),    // gray
        };

        // ---------- Round timing ----------

        [Header("Round Settings")]
        [Tooltip("Number of rounds the tournament will play.")]
        [Min(1)] public int m_RoundsToPlay = 5;

        [Tooltip("Seconds the camera holds before the round starts (tanks are spawned but disabled).")]
        public float m_RoundStartDelay = 3f;

        [Tooltip("Seconds the camera holds after a round ends before clearing tanks.")]
        public float m_RoundEndDelay = 4f;

        [Tooltip("Maximum seconds a single round can last. If the timer expires and no winner " +
                 "has emerged, the round is declared a draw.")]
        public float m_MaxRoundDuration = 90f;

        [Tooltip("Pause (seconds) between rounds, after old tanks are destroyed.")]
        public float m_BetweenRoundsDelay = 1.5f;

        // ---------- Optional hookups ----------

        [Header("Optional UI / Camera")]
        [Tooltip("Optional: a TextMeshProUGUI element used to announce round / winner messages.")]
        public TextMeshProUGUI m_AnnouncementText;

        [Tooltip("Optional: a scoreboard component that will be told to refresh each round.")]
        public ArenaScoreboard m_Scoreboard;

        [Tooltip("Optional: the project's CameraControl, so the camera follows the active tanks.")]
        public CameraControl m_CameraControl;

        // ---------- Internal state ----------

        /// <summary>Per-prefab statistics tracked across the whole tournament.</summary>
        public class TankRecord
        {
            public GameObject prefab;
            public string displayName;
            public string author;
            public Color color;
            public GameObject activeInstance;
            public int wins;
            public int rounds;
            public int survivalSeconds;
        }

        public IReadOnlyList<TankRecord> Records => m_Records;

        public int CurrentRound { get; private set; }
        public int TotalRounds => m_RoundsToPlay;

        private readonly List<TankRecord> m_Records = new List<TankRecord>();
        private bool m_TournamentRunning;

        // =========================================================================

        private void Start()
        {
            if (m_StudentTankPrefabs == null || m_StudentTankPrefabs.Count == 0)
            {
                Debug.LogError("[ArenaManager] No student tank prefabs assigned. " +
                               "Drag at least 2 prefabs into m_StudentTankPrefabs.", this);
                return;
            }
            if (m_StudentTankPrefabs.Count < 2)
            {
                Debug.LogWarning("[ArenaManager] Only one tank prefab assigned - " +
                                 "tournaments need at least 2.", this);
                return;
            }

            BuildRecords();
            StartCoroutine(RunTournament());
        }

        private void BuildRecords()
        {
            m_Records.Clear();
            for (int i = 0; i < m_StudentTankPrefabs.Count; i++)
            {
                var prefab = m_StudentTankPrefabs[i];
                if (prefab == null)
                {
                    Debug.LogWarning($"[ArenaManager] Slot {i} is empty - skipping.");
                    continue;
                }
                var aiBase = prefab.GetComponent<TankAIBase>();
                if (aiBase == null)
                {
                    Debug.LogError($"[ArenaManager] Prefab '{prefab.name}' has no TankAIBase " +
                                   "component on its root. Tournament will skip it.", prefab);
                    continue;
                }

                var record = new TankRecord
                {
                    prefab      = prefab,
                    displayName = string.IsNullOrWhiteSpace(aiBase.m_TankName) ? prefab.name : aiBase.m_TankName,
                    author      = string.IsNullOrWhiteSpace(aiBase.m_AuthorName) ? "Anonymous" : aiBase.m_AuthorName,
                    color       = ColorForIndex(i),
                };
                m_Records.Add(record);
            }
        }

        private Color ColorForIndex(int i)
        {
            if (m_TankColors == null || m_TankColors.Length == 0)
                return Color.white;
            return m_TankColors[i % m_TankColors.Length];
        }

        // ---------- Spawn point handling ----------

        private List<Vector3> GetSpawnPositions(int count)
        {
            var positions = new List<Vector3>();
            if (m_SpawnPoints != null && m_SpawnPoints.Count >= count)
            {
                foreach (var t in m_SpawnPoints)
                    if (t != null) positions.Add(t.position);
            }
            else
            {
                // Auto-generate in a circle around this GameObject.
                Vector3 center = transform.position;
                for (int i = 0; i < count; i++)
                {
                    float angle = (i / (float)count) * Mathf.PI * 2f;
                    Vector3 p = center + new Vector3(Mathf.Cos(angle), 0f, Mathf.Sin(angle)) * m_AutoSpawnRadius;
                    positions.Add(p);
                }
            }

            if (m_RandomizeSpawnPoints)
                Shuffle(positions);

            return positions;
        }

        private static void Shuffle<T>(IList<T> list)
        {
            for (int i = list.Count - 1; i > 0; i--)
            {
                int j = Random.Range(0, i + 1);
                (list[i], list[j]) = (list[j], list[i]);
            }
        }

        // =========================================================================
        // Tournament loop
        // =========================================================================

        private IEnumerator RunTournament()
        {
            m_TournamentRunning = true;
            CurrentRound = 0;

            for (int r = 1; r <= m_RoundsToPlay; r++)
            {
                CurrentRound = r;
                yield return StartCoroutine(RunRound());
                if (m_BetweenRoundsDelay > 0f)
                    yield return new WaitForSeconds(m_BetweenRoundsDelay);
            }

            yield return StartCoroutine(ShowFinalResults());
            m_TournamentRunning = false;
        }

        private IEnumerator RunRound()
        {
            // Spawn everyone.
            SpawnAllTanks();
            HookCameraTargets();

            SetTankControlEnabled(false);
            Announce($"ROUND {CurrentRound} / {m_RoundsToPlay}");
            yield return new WaitForSeconds(m_RoundStartDelay);

            // Fight!
            Announce(string.Empty);
            SetTankControlEnabled(true);

            float timer = 0f;
            int alive;
            while ((alive = CountAlive()) > 1 && timer < m_MaxRoundDuration)
            {
                timer += Time.deltaTime;
                yield return null;
            }

            // Resolve the round.
            SetTankControlEnabled(false);
            TankRecord winner = (alive == 1) ? GetLastAlive() : null;

            foreach (var rec in m_Records)
                rec.rounds++;
            if (winner != null) winner.wins++;

            string msg = winner != null
                ? $"<color=#{ColorUtility.ToHtmlStringRGB(winner.color)}>{winner.displayName}</color> WINS ROUND {CurrentRound}!"
                : $"ROUND {CurrentRound} - DRAW";
            Announce(msg);

            if (m_Scoreboard != null)
                m_Scoreboard.Refresh(m_Records, CurrentRound, m_RoundsToPlay);

            yield return new WaitForSeconds(m_RoundEndDelay);

            DestroyAllTanks();
        }

        private IEnumerator ShowFinalResults()
        {
            m_Records.Sort((a, b) => b.wins.CompareTo(a.wins));

            string text = "TOURNAMENT FINISHED!\n\n";
            for (int i = 0; i < m_Records.Count; i++)
            {
                var r = m_Records[i];
                string colored = $"<color=#{ColorUtility.ToHtmlStringRGB(r.color)}>{r.displayName}</color>";
                text += $"{i + 1}. {colored}   {r.wins} wins\n";
            }
            Announce(text);

            if (m_Scoreboard != null)
                m_Scoreboard.Refresh(m_Records, m_RoundsToPlay, m_RoundsToPlay);

            yield return null;
        }

        // =========================================================================
        // Spawning / control
        // =========================================================================

        private void SpawnAllTanks()
        {
            var positions = GetSpawnPositions(m_Records.Count);

            for (int i = 0; i < m_Records.Count; i++)
            {
                var rec = m_Records[i];
                Vector3 spawnPos = positions[i % positions.Count];

                // Face roughly toward arena center.
                Vector3 toCenter = transform.position - spawnPos;
                toCenter.y = 0f;
                Quaternion rot = toCenter.sqrMagnitude > 0.0001f
                    ? Quaternion.LookRotation(toCenter.normalized, Vector3.up)
                    : Quaternion.identity;

                rec.activeInstance = Instantiate(rec.prefab, spawnPos, rot);
                rec.activeInstance.name = $"[{i + 1}] {rec.displayName}";

                // Make sure movement/shooting know they're computer-controlled even if the
                // student forgot to set the flag in the prefab.
                var mov = rec.activeInstance.GetComponent<TankMovement>();
                if (mov != null) { mov.m_IsComputerControlled = true; mov.ControlIndex = -1; }
                var shoot = rec.activeInstance.GetComponent<TankShooting>();
                if (shoot != null) shoot.m_IsComputerControlled = true;

                // Apply tournament color if enabled.
                if (m_AssignArenaColors)
                {
                    var ai = rec.activeInstance.GetComponent<TankAIBase>();
                    if (ai != null) ai.SetTournamentColor(rec.color);
                }
            }
        }

        private void DestroyAllTanks()
        {
            // Clear camera targets BEFORE destroying the tanks; otherwise CameraControl
            // keeps references to destroyed Transforms and throws MissingReferenceException
            // every FixedUpdate (the visible symptom is a frozen camera + console spam).
            if (m_CameraControl != null)
                m_CameraControl.m_Targets = System.Array.Empty<Transform>();

            foreach (var rec in m_Records)
            {
                if (rec.activeInstance != null)
                {
                    Destroy(rec.activeInstance);
                    rec.activeInstance = null;
                }
            }
        }

        private void SetTankControlEnabled(bool enabled)
        {
            foreach (var rec in m_Records)
            {
                if (rec.activeInstance == null) continue;

                var mov = rec.activeInstance.GetComponent<TankMovement>();
                var shoot = rec.activeInstance.GetComponent<TankShooting>();
                var ai = rec.activeInstance.GetComponent<TankAIBase>();

                if (mov != null)   mov.enabled   = enabled;
                if (shoot != null) shoot.enabled = enabled;
                if (ai != null)    ai.enabled    = enabled;
            }
        }

        private int CountAlive()
        {
            int n = 0;
            foreach (var rec in m_Records)
                if (rec.activeInstance != null && rec.activeInstance.activeInHierarchy) n++;
            return n;
        }

        private TankRecord GetLastAlive()
        {
            foreach (var rec in m_Records)
                if (rec.activeInstance != null && rec.activeInstance.activeInHierarchy) return rec;
            return null;
        }

        private void HookCameraTargets()
        {
            if (m_CameraControl == null) return;
            var targets = new List<Transform>();
            foreach (var rec in m_Records)
                if (rec.activeInstance != null) targets.Add(rec.activeInstance.transform);
            m_CameraControl.m_Targets = targets.ToArray();
        }

        private void Announce(string msg)
        {
            if (m_AnnouncementText != null)
                m_AnnouncementText.text = msg;
        }

        // =========================================================================
        // Editor helpers
        // =========================================================================

#if UNITY_EDITOR
        [ContextMenu("Auto-Arrange Spawn Points In Circle")]
        private void EditorAutoArrangeSpawnPoints()
        {
            int target = Mathf.Max(2, m_StudentTankPrefabs.Count);

            // Remove old auto-created points (children named "ArenaSpawn_*").
            for (int i = transform.childCount - 1; i >= 0; i--)
            {
                var c = transform.GetChild(i);
                if (c.name.StartsWith("ArenaSpawn_"))
                    UnityEditor.Undo.DestroyObjectImmediate(c.gameObject);
            }

            m_SpawnPoints.Clear();
            for (int i = 0; i < target; i++)
            {
                float angle = (i / (float)target) * Mathf.PI * 2f;
                Vector3 p = transform.position +
                            new Vector3(Mathf.Cos(angle), 0f, Mathf.Sin(angle)) * m_AutoSpawnRadius;
                var go = new GameObject($"ArenaSpawn_{i + 1}");
                UnityEditor.Undo.RegisterCreatedObjectUndo(go, "Create Arena Spawn Point");
                go.transform.SetParent(transform, true);
                go.transform.position = p;
                go.transform.rotation = Quaternion.LookRotation((transform.position - p).normalized, Vector3.up);
                m_SpawnPoints.Add(go.transform);
            }
            UnityEditor.EditorUtility.SetDirty(this);
        }
#endif

        private void OnDrawGizmosSelected()
        {
            Gizmos.color = new Color(0.2f, 0.9f, 1f, 0.4f);
            if (m_SpawnPoints != null && m_SpawnPoints.Count > 0)
            {
                foreach (var t in m_SpawnPoints)
                    if (t != null) Gizmos.DrawWireSphere(t.position, 1.5f);
            }
            else
            {
                // Preview auto-generated ring.
                int target = Mathf.Max(2, m_StudentTankPrefabs != null ? m_StudentTankPrefabs.Count : 4);
                for (int i = 0; i < target; i++)
                {
                    float angle = (i / (float)target) * Mathf.PI * 2f;
                    Vector3 p = transform.position +
                                new Vector3(Mathf.Cos(angle), 0f, Mathf.Sin(angle)) * m_AutoSpawnRadius;
                    Gizmos.DrawWireSphere(p, 1.5f);
                }
            }
        }
    }
}
