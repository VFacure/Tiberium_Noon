using System;
using System.Xml.Serialization;

namespace SAGE.WrathEdXML.AssetDefinition;

[Serializable]
[XmlType(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:AssetDefinition")]
public class EntryInheritanceType : BaseEntryType
{
	[XmlAttribute]
	public string AssetType { get; set; }
}
