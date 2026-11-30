using System;
using System.Xml.Serialization;

namespace SAGE.WrathEdXML.AssetDefinition;

[Serializable]
[XmlType(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:AssetDefinition")]
public class EntryPoidType : BaseEntryType
{
	[XmlAttribute]
	public string Description { get; set; }

	[XmlAttribute]
	public bool IsUpperCase { get; set; }
}
