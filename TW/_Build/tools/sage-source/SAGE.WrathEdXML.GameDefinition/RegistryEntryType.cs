using System;
using System.Xml.Serialization;

namespace SAGE.WrathEdXML.GameDefinition;

[Serializable]
[XmlType(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:GameDefinition")]
public class RegistryEntryType
{
	[XmlAttribute]
	public string Key { get; set; }

	[XmlAttribute]
	public string Value { get; set; }
}
