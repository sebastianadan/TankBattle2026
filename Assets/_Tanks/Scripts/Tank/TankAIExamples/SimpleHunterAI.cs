using UnityEngine;

namespace Tanks.Complete
{
    /// <summary>
    /// EXAMPLE student tank AI - a simple aggressive hunter.
    ///
    /// Strategy:
    ///   1. Pick the closest enemy as a target.
    ///   2. Run straight toward them.
    ///   3. As soon as we have line of sight AND are inside max shot range,
    ///      stop, start charging, and release when the projected shot is on target.
    ///
    /// Students: copy this file, rename the class, then experiment with the rules!
    /// Things you can change:
    ///   - Targeting (closest? weakest? attacker?)
    ///   - When to flee (low health? surrounded?)
    ///   - When to release the shot (lead the target? aim ahead?)
    ///   - Movement patterns (strafe? zigzag?)
    /// </summary>
    public class SimpleHunterAI : TankAIBase
    {
        protected override void OnTankSpawned()
        {
            // (Optional) one-time setup when the tank spawns into the arena.
        }

        protected override void OnTankUpdate()
        {
            // 1) Find a target.
            TankAIBase target = GetNearestEnemy();
            if (target == null)
            {
                Stop();
                return;
            }

            float distance = DistanceTo(target);
            bool canSee    = HasLineOfSight(target.MyPosition);
            bool inRange   = distance < MaxShotDistance;

            // 2) If we can shoot, prioritize shooting over moving.
            if (canSee && inRange)
            {
                // Stop moving so we can aim cleanly.
                Stop();
                AimTarget = target.MyPosition;

                if (IsCharging)
                {
                    // We're charging - check if the current shot will reach the target.
                    Vector3 estimated = EstimateShotLandingPosition(CurrentChargeRatio);
                    float estDist = Vector3.Distance(estimated, MyPosition);

                    // Release once our shot's range covers the target AND we're aimed.
                    if (estDist >= distance - 2f && IsAimedAt(target.MyPosition, 1.5f))
                    {
                        ReleaseShot();
                    }
                }
                else if (CanShoot)
                {
                    StartCharging();
                }
                return;
            }

            // 3) Otherwise, close the distance.
            AimTarget = null;
            MoveTowards(target.MyPosition);
        }
    }
}
