using System;
using System.Xml.Serialization;

namespace SAGE.WrathEdXML.GameDefinition;

[Serializable]
[XmlType(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:GameDefinition")]
public class StreamType
{
	[XmlAttribute]
	public string Name { get; set; }

	[XmlAttribute]
	public string Description { get; set; }

	[XmlAttribute]
	public bool IsNameRequired { get; set; }

	public StreamType()
	{
		IsNameRequired = false;
	}
}
