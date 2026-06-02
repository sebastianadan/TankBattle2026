using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

namespace Tanks.Complete
{
    /// <summary>
    /// Base class for student-authored Tank AIs used in the classroom tournament.
    /// Students inherit from this class and override <see cref="OnTankUpdate"/> (and
    /// optionally <see cref="OnTankSpawned"/> / <see cref="OnTankDestroyed"/>) to
    /// implement their own behavior.
    ///
    /// This class takes care of:
    ///   - Telling TankMovement / TankShooting they are computer-controlled.
    ///   - Pathfinding (NavMesh) and driving the rigidbody every FixedUpdate.
    ///   - Auto-registering every alive tank in a static list so students can query enemies.
    ///   - Color tinting the tank using <see cref="m_TankColor"/>.
    ///   - Coexisting safely with the legacy TankAI auto-attach in TankMovement.Start.
    ///
    /// Students DO NOT need to touch any of the existing tank scripts. They only need
    /// to create their own subclass of this file and put it on a Tank prefab variant.
    /// </summary>
    [RequireComponent(typeof(TankMovement))]
    [RequireComponent(typeof(TankShooting))]
    [RequireComponent(typeof(TankHealth))]
    [DefaultExecutionOrder(10)] // run after TankMovement / TankShooting Awake
    public abstract class TankAIBase : MonoBehaviour
    {
        // ---------- Tank identity (shown in the scoreboard) ----------

        [Header("Tank Identity (shown in the tournament scoreboard)")]
        [Tooltip("Display name of your tank in the tournament.")]
        public string m_TankName = "Unnamed Tank";

        [Tooltip("Student or team name.")]
        public string m_AuthorName = "Anonymous";

        [Tooltip("Body color applied to any material named 'TankColor*' on the tank. " +
                 "Leave fully transparent (alpha = 0) to keep the prefab's default color.")]
        public Color m_TankColor = new Color(0f, 0f, 0f, 0f);

        // ---------- Tunables exposed to students ----------

        [Header("Behavior Tunables")]
        [Tooltip("Minimum delay between two shots fired by this AI (seconds).")]
        [Min(0.1f)] public float m_TimeBetweenShots = 1.5f;

        [Tooltip("Minimum delay between two MoveTowards repath calls when 'throttle' is true.")]
        [Min(0.05f)] public float m_RepathInterval = 0.3f;

        // ---------- Cached component references (for subclasses) ----------

        /// <summary>Movement component on this tank. Use only for read-only queries.</summary>
        protected TankMovement Movement { get; private set; }
        /// <summary>Shooting component on this tank. Prefer the helpers below over calling this directly.</summary>
        protected TankShooting Shooting { get; private set; }
        /// <summary>Health component on this tank.</summary>
        protected TankHealth Health { get; private set; }
        /// <summary>Rigidbody driving the tank.</summary>
        protected Rigidbody Body { get; private set; }

        // ---------- Public sensors (read-only) ----------

        /// <summary>World-space position of this tank.</summary>
        public Vector3 MyPosition => transform.position;
        /// <summary>Forward direction of this tank in world space.</summary>
        public Vector3 MyForward => transform.forward;
        /// <summary>Current health as a fraction 0..1.</summary>
        public float MyHealth01 => Mathf.Clamp01(m_CachedHealth / Mathf.Max(0.0001f, m_StartingHealth));
        /// <summary>Maximum world-space distance a fully charged shot from this tank will land at.</summary>
        public float MaxShotDistance { get; private set; }
        /// <summary>Are we currently charging a shot?</summary>
        public bool IsCharging => Shooting != null && Shooting.IsCharging;
        /// <summary>Current charge level 0..1 (only meaningful while <see cref="IsCharging"/>).</summary>
        public float CurrentChargeRatio => Shooting != null ? Shooting.CurrentChargeRatio : 0f;
        /// <summary>True if we can start a new shot right now (cooldown elapsed and not already charging).</summary>
        public bool CanShoot => m_ShotCooldown <= 0f && Shooting != null && !Shooting.IsCharging;
        /// <summary>Optional aim target. When set and we are not moving, the tank rotates to face this point.</summary>
        public Vector3? AimTarget { get; set; }

        // ---------- Static registry of every live AI tank ----------

        private static readonly List<TankAIBase> s_AllTanks = new List<TankAIBase>();

        /// <summary>All currently-alive AI tanks (including this one). Read-only snapshot.</summary>
        public static IReadOnlyList<TankAIBase> AllTanks => s_AllTanks;

        // ---------- Internal pathfinding/movement state ----------

        private NavMeshPath m_CurrentPath;
        private int m_CurrentCorner;
        private bool m_IsMoving;
        private float m_LastRepathTime = -100f;
        private float m_ShotCooldown;
        private float m_CachedHealth;
        private float m_StartingHealth = 100f;

        // =========================================================================
        // Unity lifecycle - sealed via private so students can't accidentally break it
        // =========================================================================

        private void Awake()
        {
            if (!isActiveAndEnabled) return;

            Movement = GetComponent<TankMovement>();
            Shooting = GetComponent<TankShooting>();
            Health   = GetComponent<TankHealth>();
            Body     = GetComponent<Rigidbody>();

            // Force computer-controlled mode on the shared tank components.
            Movement.m_IsComputerControlled = true;
            Shooting.m_IsComputerControlled = true;

            // Compute max shot range from the current shooting settings.
            MaxShotDistance = Vector3.Distance(Shooting.GetProjectilePosition(1f), transform.position);

            // Track starting health so MyHealth01 works.
            m_StartingHealth = Health.m_StartingHealth;
            m_CachedHealth = m_StartingHealth;

            // The legacy TankMovement.Start() auto-adds a TankAI component to any
            // computer-controlled tank that doesn't already have one. To avoid that
            // (it would compete with us for control), we attach a disabled TankAI
            // placeholder ourselves. Its Awake runs once but its Update never fires.
            var existing = GetComponent<TankAI>();
            if (existing == null)
            {
                existing = gameObject.AddComponent<TankAI>();
            }
            existing.enabled = false;

            ApplyTankColor();
        }

        private void OnEnable()
        {
            if (!s_AllTanks.Contains(this))
                s_AllTanks.Add(this);

            m_ShotCooldown = 0f;
            m_IsMoving = false;
            m_CurrentPath = null;
            m_CurrentCorner = 0;
            m_CachedHealth = m_StartingHealth;

            OnTankSpawned();
        }

        private void OnDisable()
        {
            s_AllTanks.Remove(this);
            OnTankDestroyed();
        }

        private void Update()
        {
            if (m_ShotCooldown > 0f)
                m_ShotCooldown -= Time.deltaTime;

            // Track current health for MyHealth01 (TankHealth keeps it private).
            // We approximate by reading the slider value, which TankHealth keeps in sync.
            if (Health != null && Health.m_Slider != null)
                m_CachedHealth = Health.m_Slider.value;

            OnTankUpdate();
        }

        private void FixedUpdate()
        {
            DrivePhysics();
        }

        // =========================================================================
        // Student-facing API: override these in your subclass
        // =========================================================================

        /// <summary>Called once when this tank spawns into the arena.</summary>
        protected virtual void OnTankSpawned() { }

        /// <summary>Called once when this tank is destroyed (round end or killed).</summary>
        protected virtual void OnTankDestroyed() { }

        /// <summary>
        /// Called every frame. THIS IS WHERE YOU WRITE YOUR AI.
        /// Use the sensor properties / methods to query the world, then call the
        /// movement and shooting actuators below to act on it.
        /// </summary>
        protected abstract void OnTankUpdate();

        // =========================================================================
        // Sensor helpers
        // =========================================================================

        /// <summary>Returns every other alive AI tank in the arena (excludes self).</summary>
        public List<TankAIBase> GetEnemies()
        {
            var result = new List<TankAIBase>(s_AllTanks.Count);
            for (int i = 0; i < s_AllTanks.Count; i++)
            {
                var t = s_AllTanks[i];
                if (t == null || t == this) continue;
                if (!t.gameObject.activeInHierarchy) continue;
                result.Add(t);
            }
            return result;
        }

        /// <summary>Returns the closest alive enemy tank, or null if no enemies remain.</summary>
        public TankAIBase GetNearestEnemy()
        {
            TankAIBase best = null;
            float bestSqr = float.MaxValue;
            for (int i = 0; i < s_AllTanks.Count; i++)
            {
                var t = s_AllTanks[i];
                if (t == null || t == this) continue;
                if (!t.gameObject.activeInHierarchy) continue;
                float d = (t.transform.position - transform.position).sqrMagnitude;
                if (d < bestSqr) { bestSqr = d; best = t; }
            }
            return best;
        }

        /// <summary>Returns the alive enemy with the LOWEST current health (good prey).</summary>
        public TankAIBase GetWeakestEnemy()
        {
            TankAIBase best = null;
            float lowestHealth = float.MaxValue;
            for (int i = 0; i < s_AllTanks.Count; i++)
            {
                var t = s_AllTanks[i];
                if (t == null || t == this) continue;
                if (!t.gameObject.activeInHierarchy) continue;
                if (t.m_CachedHealth < lowestHealth) { lowestHealth = t.m_CachedHealth; best = t; }
            }
            return best;
        }

        /// <summary>Flat-plane distance between this tank and a world position.</summary>
        public float DistanceTo(Vector3 worldPosition)
        {
            var d = worldPosition - transform.position;
            d.y = 0f;
            return d.magnitude;
        }

        /// <summary>Flat-plane distance to another tank. Returns +infinity if other is null.</summary>
        public float DistanceTo(TankAIBase other)
        {
            if (other == null) return float.PositiveInfinity;
            return DistanceTo(other.transform.position);
        }

        /// <summary>
        /// Returns true if there is no NavMesh obstacle between this tank and the target
        /// position (i.e. a shot has a clean line of sight on the navigation mesh).
        /// </summary>
        public bool HasLineOfSight(Vector3 worldPosition)
        {
            return !NavMesh.Raycast(transform.position, worldPosition, out _, NavMesh.AllAreas);
        }

        /// <summary>True if our turret forward is within <paramref name="toleranceDegrees"/> of pointing at target.</summary>
        public bool IsAimedAt(Vector3 worldPosition, float toleranceDegrees = 2f)
        {
            Vector3 to = worldPosition - transform.position;
            to.y = 0f;
            if (to.sqrMagnitude < 0.0001f) return true;
            to.Normalize();
            float dot = Vector3.Dot(transform.forward, to);
            return dot >= Mathf.Cos(toleranceDegrees * Mathf.Deg2Rad);
        }

        /// <summary>
        /// Estimate where the projectile would land if we released the shot right now
        /// at the given charge level (0..1). Ignores obstacles.
        /// </summary>
        public Vector3 EstimateShotLandingPosition(float chargeRatio01)
        {
            return Shooting.GetProjectilePosition(Mathf.Clamp01(chargeRatio01));
        }

        // =========================================================================
        // Movement actuators
        // =========================================================================

        /// <summary>
        /// Recompute a NavMesh path to the given destination and start moving toward it.
        /// Returns true if a valid path was found.
        ///
        /// When <paramref name="throttle"/> is true (default), repath requests are
        /// rate-limited to <see cref="m_RepathInterval"/>. Safe to call every frame.
        /// </summary>
        public bool MoveTowards(Vector3 worldDestination, bool throttle = true)
        {
            if (throttle && Time.time - m_LastRepathTime < m_RepathInterval)
            {
                m_IsMoving = m_CurrentPath != null && m_CurrentCorner < m_CurrentPath.corners.Length;
                return m_IsMoving;
            }
            m_LastRepathTime = Time.time;
            if (m_CurrentPath == null) m_CurrentPath = new NavMeshPath();

            if (NavMesh.CalculatePath(transform.position, worldDestination, NavMesh.AllAreas, m_CurrentPath)
                && m_CurrentPath.corners.Length > 1)
            {
                m_CurrentCorner = 1;
                m_IsMoving = true;
                return true;
            }
            m_IsMoving = false;
            return false;
        }

        /// <summary>
        /// Try to move to a random reachable point at <paramref name="distance"/> units away
        /// in the opposite direction from <paramref name="dangerPosition"/>.
        /// </summary>
        public bool FleeFrom(Vector3 dangerPosition, float distance = 12f)
        {
            Vector3 away = (transform.position - dangerPosition).normalized;
            if (away.sqrMagnitude < 0.0001f)
                away = Random.insideUnitSphere; // fallback if we're standing on top of it
            away.y = 0;
            // Add some random spread so we don't all flee in a straight line.
            away = Quaternion.AngleAxis(Random.Range(-45f, 45f), Vector3.up) * away;
            Vector3 target = transform.position + away.normalized * distance;
            return MoveTowards(target, throttle: false);
        }

        /// <summary>Stop following the current path (does not stop ongoing rotation toward AimTarget).</summary>
        public void Stop()
        {
            m_IsMoving = false;
        }

        // =========================================================================
        // Shooting actuators
        // =========================================================================

        /// <summary>Begin charging a shot. No-op if we are already charging or on cooldown.</summary>
        public void StartCharging()
        {
            if (CanShoot) Shooting.StartCharging();
        }

        /// <summary>
        /// Release the currently-charging shot. The shot is fired with the current charge level.
        /// Triggers the per-tank cooldown defined by <see cref="m_TimeBetweenShots"/>.
        /// </summary>
        public void ReleaseShot()
        {
            if (Shooting != null && Shooting.IsCharging)
            {
                Shooting.StopCharging();
                m_ShotCooldown = m_TimeBetweenShots;
            }
        }

        // =========================================================================
        // Internal physics / color
        // =========================================================================

        private void DrivePhysics()
        {
            if (m_CurrentPath == null || m_CurrentPath.corners.Length == 0)
            {
                // No path. We still allow rotation toward AimTarget so the tank can aim while idle.
                if (AimTarget.HasValue)
                    RotateToward(AimTarget.Value);
                return;
            }

            // Where should we face?
            Vector3 orientTarget = m_CurrentPath.corners[Mathf.Min(m_CurrentCorner, m_CurrentPath.corners.Length - 1)];
            if (!m_IsMoving && AimTarget.HasValue)
                orientTarget = AimTarget.Value;

            Vector3 toOrient = orientTarget - transform.position;
            toOrient.y = 0f;
            if (toOrient.sqrMagnitude < 0.0001f)
                return;
            toOrient.Normalize();

            var rb = Movement.Rigidbody;
            Vector3 forward = rb.rotation * Vector3.forward;
            float dot = Vector3.Dot(forward, toOrient);
            float signedAngle = Vector3.SignedAngle(toOrient, forward, Vector3.up);

            // Forward motion when we're aligned enough with the corner.
            float moveAmount = Mathf.Clamp01(dot) * Movement.m_Speed * Time.deltaTime;
            if (m_IsMoving && moveAmount > 1e-6f)
                rb.MovePosition(rb.position + forward * moveAmount);

            // Rotation toward target, capped by turn speed.
            float step = Mathf.Sign(signedAngle) *
                         Mathf.Min(Mathf.Abs(signedAngle), Movement.m_TurnSpeed * Time.deltaTime);
            if (Mathf.Abs(step) > 1e-6f)
                rb.MoveRotation(rb.rotation * Quaternion.AngleAxis(-step, Vector3.up));

            // Advance to next corner once close enough.
            if (Vector3.Distance(rb.position, orientTarget) < 0.5f)
                m_CurrentCorner++;

            if (m_CurrentCorner >= m_CurrentPath.corners.Length)
                m_IsMoving = false;
        }

        private void RotateToward(Vector3 worldTarget)
        {
            Vector3 to = worldTarget - transform.position;
            to.y = 0f;
            if (to.sqrMagnitude < 0.0001f) return;
            to.Normalize();
            var rb = Movement.Rigidbody;
            Vector3 forward = rb.rotation * Vector3.forward;
            float signed = Vector3.SignedAngle(to, forward, Vector3.up);
            float step = Mathf.Sign(signed) *
                         Mathf.Min(Mathf.Abs(signed), Movement.m_TurnSpeed * Time.deltaTime);
            if (Mathf.Abs(step) > 1e-6f)
                rb.MoveRotation(rb.rotation * Quaternion.AngleAxis(-step, Vector3.up));
        }

        private void ApplyTankColor()
        {
            // Alpha == 0 means "don't change the prefab color".
            if (m_TankColor.a <= 0.001f) return;

            var renderers = GetComponentsInChildren<MeshRenderer>();
            foreach (var r in renderers)
            {
                var mats = r.materials; // instantiate per-renderer materials
                for (int j = 0; j < mats.Length; j++)
                {
                    if (mats[j] != null && mats[j].name.Contains("TankColor"))
                        mats[j].color = m_TankColor;
                }
            }
        }

        /// <summary>
        /// Called by ArenaManager to override the tank color when assigning a per-slot palette.
        /// Students do not need to call this themselves.
        /// </summary>
        public void SetTournamentColor(Color c)
        {
            m_TankColor = c;
            ApplyTankColor();
        }
    }
}
