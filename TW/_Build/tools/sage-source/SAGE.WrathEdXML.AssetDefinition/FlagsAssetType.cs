using System;
using System.Xml.Serialization;

namespace SAGE.WrathEdXML.AssetDefinition;

[Serializable]
[XmlType(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:AssetDefinition")]
public class FlagsAssetType : BaseAssetType
{
	[XmlAttribute]
	public string BaseEnum { get; set; }
}
