using System;
using System.Xml;
using SAGE.WrathEdXML.AssetDefinition;

namespace SAGE;

public class EntryReferenceType : BaseEntryType
{
	public string AssetType { get; protected set; }

	public string Default { get; protected set; }

	public string Description { get; protected set; }

	public EntryReferenceType(SAGE.WrathEdXML.AssetDefinition.EntryReferenceType entry)
		: base(entry)
	{
		AssetType = entry.AssetType;
		Default = entry.Default;
		Description = entry.Description;
	}

	public override bool Compile(Uri baseUri, BinaryAsset asset, XmlNode node, GameDefinition game, string trace, ref int position, out string ErrorDescription)
	{
		bool flag = false;
		string text = string.Empty;
		if (base.IsAttribute)
		{
			if (text == string.Empty && Default != null)
			{
				text = Default;
			}
			foreach (XmlAttribute attribute in node.Attributes)
			{
				if (attribute.Name == base.id)
				{
					flag = true;
					text = attribute.Value;
					break;
				}
			}
		}
		else
		{
			foreach (XmlNode childNode in node.ChildNodes)
			{
				if (childNode.Name == "#text")
				{
					flag = true;
					text = childNode.InnerText;
					break;
				}
				if (childNode.Name == base.id)
				{
					flag = true;
					text = childNode.InnerXml;
					break;
				}
			}
		}
		if (!flag && base.IsRequired)
		{
			if (base.IsAttribute)
			{
				ErrorDescription = $"Critical Error: The required attribute {base.id} was not found in:\n{trace}";
			}
			else
			{
				ErrorDescription = $"Critical Error: The required element {base.id} was not found in:\n{trace}";
			}
			return false;
		}
		if (text != string.Empty)
		{
			uint rawType, rawInstance;
			if (RecoveryCompatibility.RawReference(text, out rawType, out rawInstance)) { asset.AssetImports.Add(position, new uint[] { rawType == 0 ? StringHasher.Hash(AssetType) : rawType, rawInstance }); position += 4; ErrorDescription = string.Empty; return true; }
			string[] array = text.Split(':');
			if (array.Length == 1)
			{
				asset.AssetImports.Add(position, new uint[2]
				{
					StringHasher.Hash(AssetType),
					StringHasher.Hash(array[0].ToLowerInvariant())
				});
			}
			else
			{
				asset.AssetImports.Add(position, new uint[2]
				{
					StringHasher.Hash(array[0]),
					StringHasher.Hash(array[1].ToLowerInvariant())
				});
			}
		}
		position += 4;
		ErrorDescription = string.Empty;
		return true;
	}
}
