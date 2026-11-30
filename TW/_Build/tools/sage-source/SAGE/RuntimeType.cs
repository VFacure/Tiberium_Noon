using System;
using SAGE.WrathEdXML.AssetDefinition;

namespace SAGE;

public class RuntimeType
{
	public BaseEntryType[] Entries { get; protected set; }

	public RuntimeType(SAGE.WrathEdXML.AssetDefinition.RuntimeType asset)
	{
		Entries = new BaseEntryType[asset.Entries.Length];
		for (int i = 0; i < Entries.Length; i++)
		{
			Type type = asset.Entries[i].GetType();
			if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryPoidType))
			{
				Entries[i] = new EntryPoidType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryPoidType);
			}
			else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryFileType))
			{
				Entries[i] = new EntryFileType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryFileType);
			}
			else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryReferenceType))
			{
				Entries[i] = new EntryReferenceType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryReferenceType);
			}
			else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryWeakReferenceType))
			{
				Entries[i] = new EntryWeakReferenceType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryWeakReferenceType);
			}
			else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryType))
			{
				Entries[i] = new EntryType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryType);
			}
			else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryRelocationType))
			{
				Entries[i] = new EntryRelocationType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryRelocationType);
			}
			else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryListType))
			{
				Entries[i] = new EntryListType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryListType);
			}
			else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryChoiceType))
			{
				Entries[i] = new EntryChoiceType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryChoiceType);
			}
			else if (type == typeof(SAGE.WrathEdXML.AssetDefinition.EntryInheritanceType))
			{
				Entries[i] = new EntryInheritanceType(asset.Entries[i] as SAGE.WrathEdXML.AssetDefinition.EntryInheritanceType);
			}
		}
	}
}
