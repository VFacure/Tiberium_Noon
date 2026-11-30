using System;
using System.Xml.Serialization;

namespace SAGE.WrathEdXML.AssetDefinition;

[Serializable]
[XmlType(Namespace = "uri:thundermods.net:SAGE:WrathEdXML:AssetDefinition")]
public class GameAssetType : BaseAssetType
{
	[XmlElement(ElementName = "EntryPoid", Type = typeof(EntryPoidType))]
	[XmlElement(ElementName = "EntryFile", Type = typeof(EntryFileType))]
	[XmlElement(ElementName = "EntryReference", Type = typeof(EntryReferenceType))]
	[XmlElement(ElementName = "EntryWeakReference", Type = typeof(EntryWeakReferenceType))]
	[XmlElement(ElementName = "Entry", Type = typeof(EntryType))]
	[XmlElement(ElementName = "EntryRelocation", Type = typeof(EntryRelocationType))]
	[XmlElement(ElementName = "EntryList", Type = typeof(EntryListType))]
	[XmlElement(ElementName = "EntryChoice", Type = typeof(EntryChoiceType))]
	[XmlElement(ElementName = "EntryInheritance", Type = typeof(EntryInheritanceType))]
	public BaseEntryType[] Entries { get; set; }

	[XmlElement]
	public RuntimeType Runtime { get; set; }

	[XmlAttribute]
	public uint TypeHash { get; set; }

	[XmlAttribute]
	public bool IsTokenized { get; set; }

	[XmlAttribute]
	public bool HasSpecialCompileHandling { get; set; }
}
