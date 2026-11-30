using System.Collections.Generic;
using SAGE.WrathEdXML.AssetDefinition;

namespace SAGE;

public abstract class BaseAssetType
{
	protected const string String = "String";

	protected const string Byte = "Byte";

	protected const string Angle = "Angle";

	protected const string Percentage = "Percentage";

	protected const string SageBool = "SageBool";

	protected const string SageInt = "SageInt";

	protected const string SageReal = "SageReal";

	protected const string SageUnsignedInt = "SageUnsignedInt";

	protected const string SageUnsignedShort = "SageUnsignedShort";

	protected const string Time = "Time";

	protected const string Velocity = "Velocity";

	public string id { get; protected set; }

	public BaseAssetType Superclass { get; set; }

	public List<BaseAssetType> Subclasses { get; protected set; }

	public BaseAssetType(SAGE.WrathEdXML.AssetDefinition.BaseAssetType asset)
	{
		id = asset.id;
		Subclasses = new List<BaseAssetType>();
	}

	public abstract int GetLength(GameDefinition game);
}
