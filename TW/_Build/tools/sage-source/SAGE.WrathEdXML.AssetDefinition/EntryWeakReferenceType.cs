using System;
using System.Xml.Serialization;

namespace SAGE.WrathEdXML.AssetDefinition;

[Serializable]
[XmlType(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:AssetDefinition")]
public class EntryWeakReferenceType : BaseEntryType
{
	[XmlAttribute]
	public string AssetType { get; set; }

	[XmlAttribute]
	public string Default { get; set; }

	[XmlAttribute]
	public string Description { get; set; }
}
