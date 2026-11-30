using System;
using System.Xml.Serialization;

namespace WrathEd.WrathEdXML.Stream;

[Serializable]
[XmlType(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:Streams")]
public abstract class Include
{
	[XmlAttribute]
	public string id { get; set; }
}
