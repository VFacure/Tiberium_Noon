using System;
using System.Xml;
using Files;
using SAGE.WrathEdXML.AssetDefinition;

namespace SAGE;

public class EntryPoidType : BaseEntryType
{
	public string Description { get; protected set; }

	public bool IsUpperCase { get; protected set; }

	public EntryPoidType(SAGE.WrathEdXML.AssetDefinition.EntryPoidType entry)
		: base(entry)
	{
		Description = entry.Description;
		IsUpperCase = entry.IsUpperCase;
	}

	public override bool Compile(Uri baseUri, BinaryAsset asset, XmlNode node, GameDefinition game, string trace, ref int position, out string ErrorDescription)
	{
		bool flag = false;
		if (base.IsAttribute)
		{
			foreach (XmlAttribute attribute in node.Attributes)
			{
				if (attribute.Name == base.id)
				{
					flag = true;
					FileHelper.SetUInt(RecoveryCompatibility.Poid(attribute.Value, IsUpperCase), position, asset.Content);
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
					FileHelper.SetUInt(RecoveryCompatibility.Poid(childNode.InnerText, IsUpperCase), position, asset.Content);
					break;
				}
				if (childNode.Name == base.id)
				{
					flag = true;
					FileHelper.SetUInt(RecoveryCompatibility.Poid(childNode.InnerXml, IsUpperCase), position, asset.Content);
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
		position += 4;
		ErrorDescription = string.Empty;
		return true;
	}
}
