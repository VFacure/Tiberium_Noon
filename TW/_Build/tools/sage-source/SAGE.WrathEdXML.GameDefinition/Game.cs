using System;
using System.Collections.Generic;
using System.Xml;
using System.Xml.Serialization;

namespace SAGE.WrathEdXML.GameDefinition;

[Serializable]
[XmlType(AnonymousType = false, Namespace = "uri:thundermods.net:SAGE:WrathEdXML:GameDefinition")]
[XmlRoot(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:GameDefinition", IsNullable = false)]
public class Game
{
	[XmlAttribute]
	public string id { get; set; }

	[XmlAttribute]
	public short ManifestVersion { get; set; }

	[XmlAttribute]
	public uint AllTypesHash { get; set; }

	[XmlAttribute]
	public string WorldBuilderVersion { get; set; }

	[XmlAttribute]
	public ColorType ThemeColor { get; set; }

	[XmlElement]
	public RegistryEntryType RegistryEntry { get; set; }

	[XmlElement]
	public List<StreamType> Stream { get; set; }

	public static Game Load(string source)
	{
		XmlReader xmlReader = XmlReader.Create(source);
		XmlSerializer xmlSerializer = new XmlSerializer(typeof(Game));
		Game result = xmlSerializer.Deserialize(xmlReader) as Game;
		xmlReader.Close();
		return result;
	}
}
