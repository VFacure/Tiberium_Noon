using System;
using System.Xml.Serialization;

namespace SAGE.WrathEdXML.AssetDefinition;

[Serializable]
[XmlType(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:AssetDefinition")]
public class EntryListType : BaseEntryType
{
	[XmlAttribute]
	public string AssetType { get; set; }

	[XmlAttribute]
	public string Description { get; set; }

	[XmlAttribute]
	public int MinLength { get; set; }

	[XmlAttribute]
	public int MaxLength { get; set; }
}
