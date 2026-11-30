using System;
using System.Xml;
using SAGE.WrathEdXML.AssetDefinition;

namespace SAGE;

public class EntryFileType : BaseEntryType
{
	public string AssetType { get; protected set; }

	public string Description { get; protected set; }

	public EntryFileType(SAGE.WrathEdXML.AssetDefinition.EntryFileType entry)
		: base(entry)
	{
		AssetType = entry.AssetType;
		Description = entry.Description;
	}

	public override bool Compile(Uri baseUri, BinaryAsset asset, XmlNode node, GameDefinition game, string trace, ref int position, out string ErrorDescription)
	{
		ErrorDescription = $"Critical Error: {typeof(EntryFileType).Name} not implemented!";
		return false;
	}
}
