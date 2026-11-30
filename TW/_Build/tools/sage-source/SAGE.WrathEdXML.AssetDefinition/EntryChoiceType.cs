using System;
using System.Xml.Serialization;

namespace SAGE.WrathEdXML.AssetDefinition;

[Serializable]
[XmlType(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:AssetDefinition")]
public class EntryChoiceType : BaseEntryType
{
	[XmlElement(ElementName = "Entry", Type = typeof(EntryType))]
	public EntryType[] Entries { get; set; }

	[XmlAttribute]
	public int MinLength { get; set; }

	[XmlAttribute]
	public int MaxLength { get; set; }
}
