using SAGE.WrathEdXML.AssetDefinition;

namespace SAGE;

public class FlagsAssetType : BaseAssetType
{
	public const int BitsInSpan = 32;

	public string BaseEnum { get; protected set; }

	public FlagsAssetType(SAGE.WrathEdXML.AssetDefinition.FlagsAssetType asset)
		: base(asset)
	{
		BaseEnum = asset.BaseEnum;
	}

	public override int GetLength(GameDefinition game)
	{
		return NumSpans(game) * 4;
	}

	private EnumAssetType GetBaseEnum(GameDefinition game)
	{
		foreach (BaseAssetType assetType in game.Assets.AssetTypes)
		{
			if (assetType.id == BaseEnum)
			{
				return assetType as EnumAssetType;
			}
		}
		return null;
	}

	public int NumSpans(GameDefinition game)
	{
		EnumAssetType baseEnum = GetBaseEnum(game);
		return (baseEnum.Enums.Length + 32 - ((!baseEnum.IsStartingNegative) ? 1 : 2)) / 32;
	}

	public bool GetUsingAll(GameDefinition game)
	{
		return GetBaseEnum(game).IsUsingAll;
	}

	public string GetValue(int span, int bit, GameDefinition game)
	{
		return GetBaseEnum(game).GetValue(span * 32 + bit);
	}

	public uint[] GetValue(string value, GameDefinition game)
	{
		int num = NumSpans(game);
		EnumAssetType baseEnum = GetBaseEnum(game);
		for (int i = 0; i < num; i++)
		{
			for (int j = 0; j < 32; j++)
			{
				if (i * 32 + j == baseEnum.Enums.Length - (baseEnum.IsStartingNegative ? 1 : 0))
				{
					return null;
				}
				if (value == baseEnum.GetValue(i * 32 + j))
				{
					return new uint[2]
					{
						(uint)i,
						(uint)(1 << j)
					};
				}
			}
		}
		return null;
	}
}
