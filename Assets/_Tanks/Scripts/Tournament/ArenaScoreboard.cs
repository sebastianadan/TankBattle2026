using System.Collections.Generic;
using TMPro;
using UnityEngine;

namespace Tanks.Complete.Tournament
{
    /// <summary>
    /// Lightweight scoreboard display for the tournament.
    /// Drop this on a UI GameObject and link a single <see cref="TextMeshProUGUI"/>.
    /// <see cref="ArenaManager"/> will call <see cref="Refresh"/> at the end of every round.
    /// </summary>
    public class ArenaScoreboard : MonoBehaviour
    {
        [Tooltip("Single TextMeshProUGUI that renders the live leaderboard.")]
        public TextMeshProUGUI m_Text;

        [Tooltip("Header line shown above the rankings. Use {round} and {total} placeholders.")]
        public string m_HeaderFormat = "ROUND {round} / {total}";

        [Tooltip("Per-row format. Use {rank}, {name}, {author}, {wins}, {rounds}.")]
        public string m_RowFormat = "{rank}. <color=#{color}>{name}</color>  ({author})  -  {wins} wins";

        public void Refresh(IReadOnlyList<ArenaManager.TankRecord> records, int currentRound, int totalRounds)
        {
            if (m_Text == null || records == null) return;

            // Sort a copy by wins descending so the leader is always on top.
            var sorted = new List<ArenaManager.TankRecord>(records);
            sorted.Sort((a, b) => b.wins.CompareTo(a.wins));

            var sb = new System.Text.StringBuilder();
            sb.AppendLine(m_HeaderFormat
                .Replace("{round}", currentRound.ToString())
                .Replace("{total}", totalRounds.ToString()));
            sb.AppendLine();

            for (int i = 0; i < sorted.Count; i++)
            {
                var r = sorted[i];
                string row = m_RowFormat
                    .Replace("{rank}",   (i + 1).ToString())
                    .Replace("{name}",   r.displayName)
                    .Replace("{author}", r.author)
                    .Replace("{wins}",   r.wins.ToString())
                    .Replace("{rounds}", r.rounds.ToString())
                    .Replace("{color}",  ColorUtility.ToHtmlStringRGB(r.color));
                sb.AppendLine(row);
            }

            m_Text.text = sb.ToString();
        }
    }
}
