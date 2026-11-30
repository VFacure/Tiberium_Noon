using System;
using System.Globalization;
using System.Text.RegularExpressions;

namespace SAGE;

public static class RecoveryCompatibility
{
    // Opt-in for decompiled XML whose POIDs are stored as original hexadecimal values.
    public static bool Enabled;
    public static uint Poid(string value, bool upper)
    {
        if (Enabled && Regex.IsMatch(value, "^[0-9A-Fa-f]{8}$"))
            return uint.Parse(value, NumberStyles.HexNumber, CultureInfo.InvariantCulture);
        if (value.StartsWith("hash:", StringComparison.Ordinal)) value = value.Substring(5);
        return StringHasher.Hash(upper ? value : value.ToLowerInvariant());
    }
    public static bool RawReference(string value, out uint type, out uint instance)
    {
        type = instance = 0;
        if (!Enabled) return false;
        Match match = Regex.Match(value, @"^Asset not found in stream: \[(?:([a-fA-F0-9]{8}):)?([a-fA-F0-9]{8})\]$");
        if (!match.Success) return false;
        if (match.Groups[1].Success) type = Convert.ToUInt32(match.Groups[1].Value, 16);
        instance = Convert.ToUInt32(match.Groups[2].Value, 16);
        return true;
    }
}
