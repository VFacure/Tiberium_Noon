using System;
using System.Xml.Serialization;

namespace SAGE.WrathEdXML.AssetDefinition;

[Serializable]
[XmlType(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:AssetDefinition")]
public class EnumAssetType : BaseAssetType
{
	[XmlElement]
	public string[] Entry { get; set; }

	[XmlAttribute]
	public bool IsUsingAll { get; set; }

	[XmlAttribute]
	public bool IsStartingNegative { get; set; }

	public EnumAssetType()
	{
		IsUsingAll = false;
		IsStartingNegative = false;
	}
}
