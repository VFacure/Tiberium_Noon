using System;
using System.Collections.Generic;
using System.IO;
using SAGE;

namespace SAGE.Compiler;

internal static class RecoveryTypeResolution
{
    private static readonly Dictionary<uint, List<uint>> External = new Dictionary<uint, List<uint>>();
    internal static void LoadExternal(GameDefinition game) {
        External.Clear();
        string folder = Path.Combine(game.DefinitionPath, "ReferenceManifests");
        string[] paths = Directory.Exists(folder) ? Directory.GetFiles(folder, "*.manifest") : new string[] { Path.Combine(game.DefinitionPath, "global" + game.WorldBuilderVersion + ".manifest") };
        foreach (string path in paths) {
            if (!System.IO.File.Exists(path)) continue;
            var stream = new SAGE.Stream.File(System.IO.File.ReadAllBytes(path));
            foreach (var entry in stream.AssetEntries) {
                List<uint> types;
                if (!External.TryGetValue(entry.InstanceId, out types)) External.Add(entry.InstanceId, types = new List<uint>());
                if (!types.Contains(entry.TypeId)) types.Add(entry.TypeId);
            }
        }
    }
    // WrathEd's usual resolver visits GameAsset inheritance only. AudioEvent
    // inherits ordinary Asset types, so BaseAudioEventInfo needs this traversal.
    internal static bool Resolve(GameDefinition game, List<Asset> candidates, uint[] reference)
    {
        uint? found = null;
        HashSet<uint> candidateTypes = new HashSet<uint>();
        foreach (Asset candidate in candidates) candidateTypes.Add(candidate.TypeId);
        List<uint> external;
        if (External.TryGetValue(reference[1], out external)) foreach (uint type in external) candidateTypes.Add(type);
        foreach (uint candidateType in candidateTypes)
        {
            foreach (GameAssetType definition in game.Assets.GameAssetTypes)
            {
                if (StringHasher.Hash(definition.id) != candidateType) continue;
                if (!Derives(game, definition, reference[0], new HashSet<string>())) continue;
                if (found.HasValue && found.Value != candidateType)
                    throw new InvalidOperationException("Ambiguous inherited asset reference: " + reference[1].ToString("x8"));
                found = candidateType;
            }
        }
        if (!found.HasValue) return false;
        reference[0] = found.Value; return true;
    }
    private static bool Derives(GameDefinition game, BaseAssetType type, uint target, HashSet<string> seen)
    {
        if (StringHasher.Hash(type.id) == target) return true;
        if (!seen.Add(type.id)) return false;
        BaseEntryType[] entries = null;
        GameAssetType gameType = type as GameAssetType;
        AssetType assetType = type as AssetType;
        if (gameType != null) entries = gameType.Entries;
        else if (assetType != null) entries = assetType.Entries;
        if (entries == null) return false;
        foreach (BaseEntryType entry in entries)
        {
            EntryInheritanceType inheritance = entry as EntryInheritanceType;
            if (inheritance == null) continue;
            foreach (BaseAssetType parent in game.Assets.AssetTypes)
                if (parent.id == inheritance.AssetType && Derives(game, parent, target, seen)) return true;
            foreach (GameAssetType parent in game.Assets.GameAssetTypes)
                if (parent.id == inheritance.AssetType && Derives(game, parent, target, seen)) return true;
        }
        return false;
    }
}
