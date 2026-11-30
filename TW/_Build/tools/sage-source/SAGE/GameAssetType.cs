using System;
using SAGE.WrathEdXML.AssetDefinition;

namespace SAGE;

public class GameAssetType : BaseAssetType
{
	public BaseEntryType[] Entries { get; protected set; }

	public RuntimeType Runtime { get; protected set; }

	public uint TypeHash { get; protected set; }

	public bool IsTokenized { get; protected set; }

	public bool HasSpecialCompileHandling { get; protected set; }

	public GameAssetType(SAGE.WrathEdXML.AssetDefinition.GameAssetType asset)
		: base(asset)
	{
		if (asset.Entries != null)
		{
			Entries = new BaseEntryType[asset.Entries.Length];
			for (int i = 0; i < Entries.Length; i++)
			{
				Type type = asset.Entries[i].GetType();
				if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryPoidType))
				{
					Entries[i] = new EntryPoidType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryPoidType);
				}
				else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryFileType))
				{
					Entries[i] = new EntryFileType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryFileType);
				}
				else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryReferenceType))
				{
					Entries[i] = new EntryReferenceType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryReferenceType);
				}
				else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryWeakReferenceType))
				{
					Entries[i] = new EntryWeakReferenceType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryWeakReferenceType);
				}
				else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryType))
				{
					Entries[i] = new EntryType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryType);
				}
				else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryRelocationType))
				{
					Entries[i] = new EntryRelocationType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryRelocationType);
				}
				else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryListType))
				{
					Entries[i] = new EntryListType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryListType);
				}
				else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryChoiceType))
				{
					Entries[i] = new EntryChoiceType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryChoiceType);
				}
				else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryInheritanceType))
				{
					Entries[i] = new EntryInheritanceType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryInheritanceType);
				}
			}
		}
		if (asset.Runtime != null)
		{
			Runtime = new RuntimeType(asset.Runtime);
		}
		TypeHash = asset.TypeHash;
		HasSpecialCompileHandling = asset.HasSpecialCompileHandling;
	}

	public override int GetLength(GameDefinition game)
	{
		int num = 0;
		BaseEntryType[] array = null;
		array = ((Runtime == null) ? Entries : Runtime.Entries);
		if (array != null)
		{
			BaseEntryType[] array2 = array;
			foreach (BaseEntryType baseEntryType in array2)
			{
				Type type = baseEntryType.GetType();
				if (type == typeof(EntryInheritanceType))
				{
					EntryInheritanceType entryInheritanceType = baseEntryType as EntryInheritanceType;
					bool flag = false;
					foreach (GameAssetType gameAssetType in game.Assets.GameAssetTypes)
					{
						if (gameAssetType.id == entryInheritanceType.AssetType)
						{
							flag = true;
							num += gameAssetType.GetLength(game);
							break;
						}
					}
					if (flag)
					{
						continue;
					}
					foreach (BaseAssetType assetType in game.Assets.AssetTypes)
					{
						if (assetType.id == entryInheritanceType.AssetType)
						{
							flag = true;
							num += assetType.GetLength(game);
							break;
						}
					}
				}
				else if (type == typeof(EntryType))
				{
					if (baseEntryType.IsVoid)
					{
						num += 4 - (num & 3);
						continue;
					}
					EntryType entryType = baseEntryType as EntryType;
					switch (entryType.AssetType)
					{
					case "String":
						num += 8;
						continue;
					case "Angle":
					case "Percentage":
					case "SageInt":
					case "SageReal":
					case "SageUnsignedInt":
					case "Time":
					case "Velocity":
						num += 4;
						continue;
					case "SageUnsignedShort":
						num += 2;
						continue;
					case "Byte":
					case "SageBool":
						num++;
						continue;
					}
					foreach (BaseAssetType assetType2 in game.Assets.AssetTypes)
					{
						if (assetType2.id == entryType.AssetType)
						{
							num += assetType2.GetLength(game);
							break;
						}
					}
				}
				else if (type == typeof(EntryChoiceType))
				{
					EntryChoiceType entryChoiceType = baseEntryType as EntryChoiceType;
					num = ((entryChoiceType.MaxLength != 1) ? (num + 8) : (num + 4));
				}
				else if (type == typeof(EntryFileType) || type == typeof(EntryListType))
				{
					num += 8;
				}
				else if (type == typeof(EntryPoidType) || type == typeof(EntryReferenceType) || type == typeof(EntryWeakReferenceType) || type == typeof(EntryRelocationType))
				{
					num += 4;
				}
			}
		}
		return num;
	}
}
