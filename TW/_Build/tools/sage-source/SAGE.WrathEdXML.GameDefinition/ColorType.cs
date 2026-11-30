using System;
using System.Xml.Serialization;

namespace SAGE.WrathEdXML.GameDefinition;

[Serializable]
[XmlType(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:GameDefinition")]
public enum ColorType
{
	RED,
	GREEN,
	BLUE
}
