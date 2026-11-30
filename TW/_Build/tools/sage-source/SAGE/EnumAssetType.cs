using SAGE.WrathEdXML.AssetDefinition;

namespace SAGE;

public class EnumAssetType : BaseAssetType
{
	public string[] Enums { get; protected set; }

	public bool IsUsingAll { get; protected set; }

	public bool IsStartingNegative { get; protected set; }

	public EnumAssetType(SAGE.WrathEdXML.AssetDefinition.EnumAssetType asset)
		: base(asset)
	{
		Enums = asset.Entry;
		IsUsingAll = asset.IsUsingAll;
		IsStartingNegative = asset.IsStartingNegative;
	}

	public override int GetLength(GameDefinition game)
	{
		return 4;
	}

	public string GetValue(int index)
	{
		if (IsStartingNegative)
		{
			return Enums[index + 1];
		}
		return Enums[index];
	}

	public string GetValue(uint index)
	{
		if (IsStartingNegative)
		{
			return Enums[index + 1];
		}
		return Enums[index];
	}

	public uint GetValue(string name)
	{
		if (name == string.Empty)
		{
			if (IsStartingNegative)
			{
				return uint.MaxValue;
			}
			return 0u;
		}
		for (uint num = 0u; num < Enums.Length; num++)
		{
			if (Enums[num] == name)
			{
				if (IsStartingNegative)
				{
					return num - 1;
				}
				return num;
			}
		}
		if (IsStartingNegative)
		{
			return uint.MaxValue;
		}
		return 0u;
	}
}
