using System;
using System.Xml.Serialization;

namespace SAGE.Xml;

[Serializable]
[XmlType(Namespace = "uri:ea.com:eala:asset")]
public class Defines
{
	[XmlElement]
	public Define[] Define { get; set; }
}
