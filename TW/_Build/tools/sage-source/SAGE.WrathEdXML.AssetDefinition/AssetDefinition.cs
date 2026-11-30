using System;
using System.Xml;
using System.Xml.Serialization;

namespace SAGE.WrathEdXML.AssetDefinition;

[Serializable]
[XmlType(AnonymousType = false, Namespace = "uri:thundermods.net:SAGE:WrathEdXML:AssetDefinition")]
[XmlRoot(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:AssetDefinition", IsNullable = false)]
public class AssetDefinition
{
	[XmlElement(ElementName = "Asset", Type = typeof(AssetType))]
	[XmlElement(ElementName = "EnumAsset", Type = typeof(EnumAssetType))]
	[XmlElement(ElementName = "FlagsAsset", Type = typeof(FlagsAssetType))]
	[XmlElement(ElementName = "GameAsset", Type = typeof(GameAssetType))]
	public BaseAssetType[] Assets { get; set; }

	public static AssetDefinition Load(string source)
	{
		try
		{
			XmlReader xmlReader = XmlReader.Create(source);
			XmlSerializer xmlSerializer = new XmlSerializer(typeof(AssetDefinition));
			AssetDefinition result = xmlSerializer.Deserialize(xmlReader) as AssetDefinition;
			xmlReader.Close();
			return result;
		}
		catch
		{
			return null;
		}
	}
}
