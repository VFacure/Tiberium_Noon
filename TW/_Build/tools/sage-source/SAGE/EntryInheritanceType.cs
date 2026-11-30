using System;
using System.Xml;
using SAGE.WrathEdXML.AssetDefinition;

namespace SAGE;

public class EntryInheritanceType : BaseEntryType
{
	public string AssetType { get; protected set; }

	public EntryInheritanceType(SAGE.WrathEdXML.AssetDefinition.EntryInheritanceType entry)
		: base(entry)
	{
		AssetType = entry.AssetType;
	}

	public override bool Compile(Uri baseUri, BinaryAsset asset, XmlNode node, GameDefinition game, string trace, ref int position, out string ErrorDescription)
	{
		foreach (GameAssetType gameAssetType in game.Assets.GameAssetTypes)
		{
			if (!(gameAssetType.id == AssetType))
			{
				continue;
			}
			if (gameAssetType.Entries != null)
			{
				BaseEntryType[] entries = gameAssetType.Entries;
				foreach (BaseEntryType baseEntryType in entries)
				{
					if (!baseEntryType.Compile(baseUri, asset, node, game, trace, ref position, out ErrorDescription))
					{
						return false;
					}
				}
			}
			ErrorDescription = string.Empty;
			return true;
		}
		foreach (BaseAssetType assetType2 in game.Assets.AssetTypes)
		{
			if (!(assetType2.id == AssetType))
			{
				continue;
			}
			AssetType assetType = assetType2 as AssetType;
			if (assetType.Entries != null)
			{
				BaseEntryType[] entries2 = assetType.Entries;
				foreach (BaseEntryType baseEntryType2 in entries2)
				{
					if (!baseEntryType2.Compile(baseUri, asset, node, game, trace, ref position, out ErrorDescription))
					{
						return false;
					}
				}
			}
			ErrorDescription = string.Empty;
			return true;
		}
		ErrorDescription = string.Empty;
		return true;
	}
}
