using UnityEngine;

namespace Tanks.Complete
{
    /// <summary>
    /// EXAMPLE student tank AI - a cautious sniper.
    ///
    /// Strategy:
    ///   - Prefer the weakest visible enemy (finish them off).
    ///   - Try to stay near the EDGE of our shooting range so closer enemies
    ///     have to approach us before they can hit back.
    ///   - If anyone gets too close, kite away from them before re-engaging.
    ///   - Below 30% health, flee from the nearest enemy for a while.
    /// </summary>
    public class SniperAI : TankAIBase
    {
        [Header("Sniper tuning")]
        [Tooltip("Distance we try to maintain from our target (fraction of MaxShotDistance).")]
        [Range(0.5f, 0.95f)] public float m_PreferredRangeRatio = 0.85f;

        [Tooltip("If an enemy is closer than this, we kite away from them.")]
        public float m_KiteDistance = 6f;

        [Tooltip("Below this fraction of starting health we go into flee mode.")]
        [Range(0.05f, 0.6f)] public float m_LowHealthThreshold = 0.3f;

        protected override void OnTankUpdate()
        {
            // -------- Pick a target --------
            // Prefer the weakest enemy we can actually shoot at; fallback to nearest.
            TankAIBase weak = GetWeakestEnemy();
            TankAIBase near = GetNearestEnemy();
            TankAIBase target = (weak != null && HasLineOfSight(weak.MyPosition)) ? weak : near;

            if (target == null) { Stop(); return; }

            float distance = DistanceTo(target);

            // -------- Survival: flee at low health --------
            if (MyHealth01 < m_LowHealthThreshold && near != null)
            {
                AimTarget = null;
                FleeFrom(near.MyPosition, 15f);
                return;
            }

            // -------- Kiting: keep distance from nearest enemy --------
            if (near != null && DistanceTo(near) < m_KiteDistance)
            {
                AimTarget = near.MyPosition;
                FleeFrom(near.MyPosition, m_KiteDistance + 4f);
                return;
            }

            // -------- Engagement --------
            float preferredRange = MaxShotDistance * m_PreferredRangeRatio;
            bool canSee = HasLineOfSight(target.MyPosition);

            if (canSee && distance <= MaxShotDistance)
            {
                // In firing window.
                AimTarget = target.MyPosition;

                if (Mathf.Abs(distance - preferredRange) > 3f)
                {
                    // Adjust position to settle at preferred range.
                    Vector3 dirFromTarget = (MyPosition - target.MyPosition).normalized;
                    Vector3 desiredSpot = target.MyPosition + dirFromTarget * preferredRange;
                    MoveTowards(desiredSpot);
                }
                else
                {
                    Stop();
                }

                if (IsCharging)
                {
                    Vector3 estLand = EstimateShotLandingPosition(CurrentChargeRatio);
                    float estDist = Vector3.Distance(estLand, MyPosition);
                    if (estDist >= distance - 1.5f && IsAimedAt(target.MyPosition, 1f))
                        ReleaseShot();
                }
                else if (CanShoot)
                {
                    StartCharging();
                }
            }
            else
            {
                // No clean shot - reposition to get one.
                AimTarget = null;
                MoveTowards(target.MyPosition);
            }
        }
    }
}
