using System;
using System.Xml.Serialization;

namespace SAGE.Xml;

[Serializable]
[XmlType(Namespace = "uri:ea.com:eala:asset")]
public class Include
{
	[XmlAttribute(AttributeName = "type")]
	public IncludeType Type { get; set; }

	[XmlAttribute(AttributeName = "source")]
	public string Source { get; set; }
}
