using System;
using System.Xml.Serialization;

namespace SAGE.WrathEdXML.AssetDefinition;

[Serializable]
[XmlType(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:AssetDefinition")]
public abstract class BaseEntryType
{
	[XmlAttribute]
	public string id { get; set; }

	[XmlAttribute]
	public bool IsAttribute { get; set; }

	[XmlAttribute]
	public bool IsRequired { get; set; }

	[XmlAttribute]
	public bool IsVoid { get; set; }

	public BaseEntryType()
	{
		IsAttribute = false;
		IsRequired = false;
		IsVoid = false;
	}
}
