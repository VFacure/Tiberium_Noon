using System;
using System.Collections.Generic;
using System.Xml.Serialization;

namespace WrathEd.WrathEdXML.Stream;

[Serializable]
[XmlType(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:Streams")]
public class Stream
{
	[XmlAttribute]
	public string id { get; set; }

	[XmlAttribute]
	public string Version { get; set; }

	[XmlElement]
	public Patch PatchedStream { get; set; }

	[XmlElement]
	public List<Reference> ReferencedStream { get; set; }
}
