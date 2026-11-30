using System;
using System.Collections.Generic;
using System.Xml;
using Files;
using SAGE.WrathEdXML.AssetDefinition;

namespace SAGE;

public class EntryChoiceType : BaseEntryType
{
	private const string LessThenMinElements = "Critical Error:\n{0} has less then {1} {2} elements.";

	private const string MoreThenMaxElements = "Critical Error:\n{0} has more then {1} {2} elements.";

	public EntryType[] Entries { get; protected set; }

	public int MinLength { get; protected set; }

	public int MaxLength { get; protected set; }

	public EntryChoiceType(SAGE.WrathEdXML.AssetDefinition.EntryChoiceType entry)
		: base(entry)
	{
		Entries = new EntryType[entry.Entries.Length];
		for (int i = 0; i < Entries.Length; i++)
		{
			Entries[i] = new EntryType(entry.Entries[i]);
		}
		MinLength = entry.MinLength;
		MaxLength = entry.MaxLength;
	}

	public override bool Compile(Uri baseUri, BinaryAsset asset, XmlNode node, GameDefinition game, string trace, ref int position, out string ErrorDescription)
	{
		List<XmlNode> list = new List<XmlNode>();
		foreach (XmlNode childNode in node.ChildNodes)
		{
			EntryType[] entries = Entries;
			foreach (EntryType entryType in entries)
			{
				if (childNode.Name == entryType.id)
				{
					list.Add(childNode);
					break;
				}
			}
		}
		if (list.Count < MinLength)
		{
			ErrorDescription = $"Critical Error:\n{trace} has less then {MinLength} {base.id} elements.";
			return false;
		}
		if (MaxLength != 0 && list.Count > MaxLength)
		{
			ErrorDescription = $"Critical Error:\n{trace} has more then {MaxLength} {base.id} elements.";
			return false;
		}
		if (list.Count == 0)
		{
			if (MaxLength == 1)
			{
				position += 4;
			}
			else
			{
				position += 8;
			}
		}
		else if (MaxLength == 1)
		{
			EntryType[] entries2 = Entries;
			foreach (EntryType entryType2 in entries2)
			{
				if (!(list[0].Name == entryType2.id))
				{
					continue;
				}
				foreach (BaseAssetType assetType3 in game.Assets.AssetTypes)
				{
					if (!(assetType3.id == entryType2.AssetType))
					{
						continue;
					}
					int length = assetType3.GetLength(game);
					BinaryAsset binaryAsset = new BinaryAsset(length);
					FileHelper.SetUInt(StringHasher.Hash(entryType2.AssetType), position, asset.Content);
					asset.SubAssets.Add(-1, binaryAsset);
					trace = trace + "." + base.id;
					AssetType assetType = assetType3 as AssetType;
					int position2 = 0;
					BaseEntryType[] entries3 = assetType.Entries;
					foreach (BaseEntryType baseEntryType in entries3)
					{
						if (!baseEntryType.Compile(baseUri, binaryAsset, list[0], game, trace, ref position2, out ErrorDescription))
						{
							return false;
						}
					}
					break;
				}
				break;
			}
			position += 4;
		}
		else
		{
			FileHelper.SetInt(list.Count, position, asset.Content);
			position += 4;
			if (list.Count != 0)
			{
				BinaryAsset binaryAsset2 = new BinaryAsset(list.Count * 4);
				asset.SubAssets.Add(position, binaryAsset2);
				int num = 0;
				foreach (XmlNode item in list)
				{
					EntryType[] entries4 = Entries;
					foreach (EntryType entryType3 in entries4)
					{
						if (!(item.Name == entryType3.id))
						{
							continue;
						}
						foreach (BaseAssetType assetType4 in game.Assets.AssetTypes)
						{
							if (!(assetType4.id == entryType3.AssetType))
							{
								continue;
							}
							int length2 = assetType4.GetLength(game);
							BinaryAsset binaryAsset3 = new BinaryAsset(length2 + 4);
							FileHelper.SetUInt(StringHasher.Hash(entryType3.AssetType), 0, binaryAsset3.Content);
							binaryAsset2.SubAssets.Add(num, binaryAsset3);
							num += 4;
							string trace2 = trace + "." + base.id;
							AssetType assetType2 = assetType4 as AssetType;
							int position3 = 4;
							BaseEntryType[] entries5 = assetType2.Entries;
							foreach (BaseEntryType baseEntryType2 in entries5)
							{
								if (!baseEntryType2.Compile(baseUri, binaryAsset3, item, game, trace2, ref position3, out ErrorDescription))
								{
									return false;
								}
							}
							break;
						}
						break;
					}
				}
			}
			position += 4;
		}
		ErrorDescription = string.Empty;
		return true;
	}
}
