using System;
using System.Collections.Generic;
using System.Text.RegularExpressions;
using System.Xml;
using SAGE;
using Files;

namespace SAGE.Compiler;

// Preserve references whose names were absent from every available manifest.
// The original type/instance numbers are authoritative; never hash placeholder prose.
internal static class RecoveryReferences
{
    private static readonly Regex Placeholder = new Regex(@"Asset not found in stream: \[([a-fA-F0-9]{8}):([a-fA-F0-9]{8})\]");
    private static readonly Dictionary<ulong, uint[]> Original = new Dictionary<ulong, uint[]>();
    private static ulong Key(uint type, uint instance) { return ((ulong)type << 32) | instance; }
    private static string ConvertReference(Match match)
    {
        uint type = Convert.ToUInt32(match.Groups[1].Value, 16), instance = Convert.ToUInt32(match.Groups[2].Value, 16);
        string aliasType = "__RecoveryRawReference";
        string aliasInstance = "__recovery_" + type.ToString("x8") + "_" + instance.ToString("x8");
        ulong key = Key(StringHasher.Hash(aliasType), StringHasher.Hash(aliasInstance));
        uint[] existing;
        if (Original.TryGetValue(key, out existing) && (existing[0] != type || existing[1] != instance))
            throw new InvalidOperationException("Recovery reference alias collision.");
        Original[key] = new uint[] { type, instance };
        return aliasType + ":" + aliasInstance;
    }
    internal static void Prepare(XmlNode node)
    {
        if (node.Attributes != null)
            foreach (XmlAttribute attribute in node.Attributes)
                if (attribute.Value.Contains("Asset not found in stream:"))
                    attribute.Value = Placeholder.Replace(attribute.Value, ConvertReference);
        foreach (XmlNode child in node.ChildNodes)
        {
            if (child.NodeType == XmlNodeType.Text || child.NodeType == XmlNodeType.CDATA)
            {
                if (child.Value.Contains("Asset not found in stream:"))
                    child.Value = Placeholder.Replace(child.Value, ConvertReference);
            }
            else Prepare(child);
        }
    }
    internal static void Restore(BinaryAsset binary)
    {
        foreach (uint[] pair in binary.AssetImports.Values)
        {
            uint[] original;
            if (Original.TryGetValue(Key(pair[0], pair[1]), out original))
            { pair[0] = original[0]; pair[1] = original[1]; }
        }
        foreach (BinaryAsset child in binary.SubAssets.Values) Restore(child);
    }
}
