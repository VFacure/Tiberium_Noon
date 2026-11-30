using System;
using System.Collections.Generic;
using SAGE.WrathEdXML.AssetDefinition;

namespace SAGE;

public class AssetDefinition
{
	public List<BaseAssetType> AssetTypes { get; protected set; }

	public List<GameAssetType> GameAssetTypes { get; protected set; }

	public AssetDefinition()
	{
		AssetTypes = new List<BaseAssetType>();
		GameAssetTypes = new List<GameAssetType>();
	}

	public AssetDefinition(SAGE.WrathEdXML.AssetDefinition.AssetDefinition assetDefintion)
	{
		AssetTypes = new List<BaseAssetType>();
		GameAssetTypes = new List<GameAssetType>();
		if (assetDefintion == null || assetDefintion.Assets == null)
		{
			return;
		}
		for (int i = 0; i < assetDefintion.Assets.Length; i++)
		{
			Type type = assetDefintion.Assets[i].GetType();
			if (type == typeof(SAGE.WrathEdXML.AssetDefinition.AssetType))
			{
				AssetTypes.Add(new AssetType(assetDefintion.Assets[i] as SAGE.WrathEdXML.AssetDefinition.AssetType));
			}
			else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EnumAssetType))
			{
				AssetTypes.Add(new EnumAssetType(assetDefintion.Assets[i] as SAGE.WrathEdXML.AssetDefinition.EnumAssetType));
			}
			else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.FlagsAssetType))
			{
				AssetTypes.Add(new FlagsAssetType(assetDefintion.Assets[i] as SAGE.WrathEdXML.AssetDefinition.FlagsAssetType));
			}
			else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.GameAssetType))
			{
				GameAssetTypes.Add(new GameAssetType(assetDefintion.Assets[i] as SAGE.WrathEdXML.AssetDefinition.GameAssetType));
			}
		}
	}

	public void Merge(AssetDefinition source)
	{
		AssetTypes.AddRange(source.AssetTypes);
		GameAssetTypes.AddRange(source.GameAssetTypes);
	}
}
