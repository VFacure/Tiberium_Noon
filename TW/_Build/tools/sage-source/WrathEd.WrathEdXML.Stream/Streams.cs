using System;
using System.Collections.Generic;
using System.Text;
using System.Xml;
using System.Xml.Serialization;

namespace WrathEd.WrathEdXML.Stream;

[Serializable]
[XmlType(AnonymousType = false, Namespace = "uri:thundermods.net:SAGE:WrathEdXML:Streams")]
[XmlRoot(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:Streams", IsNullable = false)]
public class Streams
{
	[XmlElement]
	public List<Stream> Stream { get; set; }

	public static Streams Load(string source)
	{
		try
		{
			XmlReader xmlReader = XmlReader.Create(source);
			XmlSerializer xmlSerializer = new XmlSerializer(typeof(Streams));
			Streams result = xmlSerializer.Deserialize(xmlReader) as Streams;
			xmlReader.Close();
			return result;
		}
		catch
		{
			return null;
		}
	}

	public void Save(string path)
	{
		XmlWriterSettings xmlWriterSettings = new XmlWriterSettings();
		xmlWriterSettings.Encoding = Encoding.UTF8;
		xmlWriterSettings.Indent = true;
		xmlWriterSettings.IndentChars = "\t";
		xmlWriterSettings.NewLineOnAttributes = true;
		XmlWriter xmlWriter = XmlWriter.Create(path, xmlWriterSettings);
		XmlSerializer xmlSerializer = new XmlSerializer(typeof(Streams));
		xmlSerializer.Serialize(xmlWriter, this);
		xmlWriter.Close();
	}
}
