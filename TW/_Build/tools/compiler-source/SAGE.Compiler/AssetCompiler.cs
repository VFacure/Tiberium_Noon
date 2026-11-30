using System;
using System.CodeDom.Compiler;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Text;
using System.Threading;
using System.Xml;
using DDS;
using Files;
using Microsoft.CSharp;
using SAGE.Stream;
using SAGE.Types;
using SAGE.Xml;

namespace SAGE.Compiler;

public static class AssetCompiler
{
 private static readonly Dictionary<string, CompilerResults> HandlerAssemblyCache = new Dictionary<string, CompilerResults>(StringComparer.OrdinalIgnoreCase);
 private static CompilerResults CachedHandler(CSharpCodeProvider provider, CompilerParameters options, string path) {
  CompilerResults result;
  if (!HandlerAssemblyCache.TryGetValue(path, out result)) {
   result = provider.CompileAssemblyFromFile(options, path);
   HandlerAssemblyCache.Add(path, result);
  }
  return result;
 }

	public static Dictionary<string, Asset> TempAssets;

	public static Dictionary<string, Asset> Assets;

	private static GameDefinition game;

	private const string xmlNameSpace = "uri:ea.com:eala:asset";

	private const string DDS = "DDS";

	private const string String = "String";

	private const string Byte = "Byte";

	private const string SByte = "SByte";

	private const string Angle = "Angle";

	private const string Percentage = "Percentage";

	private const string SageBool = "SageBool";

	private const string SageInt = "SageInt";

	private const string SageReal = "SageReal";

	private const string SageUnsignedInt = "SageUnsignedInt";

	private const string SageUnsignedShort = "SageUnsignedShort";

	private const string Time = "Time";

	private const string Velocity = "Velocity";

	static AssetCompiler()
	{
		TempAssets = new Dictionary<string, Asset>();
		Assets = new Dictionary<string, Asset>();
	}

	private static void DecompileEntry(SAGE.Stream.File stream, List<SAGE.Stream.File> referencedStreams, BaseEntryType baseEntry, XmlDocument document, XmlNode entryNode, List<AssetReference> assetReferences, byte[] bin, byte[] imp, byte[] relo, ref int binPosition)
	{
		if (baseEntry.IsVoid)
		{
			binPosition += 4 - binPosition % 4;
			return;
		}
		Type type = baseEntry.GetType();
		if (baseEntry.IsAttribute)
		{
			XmlAttribute xmlAttribute = document.CreateAttribute(baseEntry.id);
			if (type == typeof(EntryPoidType))
			{
				uint uInt = FileHelper.GetUInt(binPosition, bin);
				binPosition += 4;
				if (uInt != 0)
				{
					xmlAttribute.Value += $"{uInt:X08}";
					entryNode.Attributes.Append(xmlAttribute);
				}
			}
			if (type == typeof(EntryReferenceType))
			{
				int num = FileHelper.GetInt(binPosition, bin);
				if (game.ManifestVersion != 5)
				{
					num--;
				}
				bool flag = false;
				for (int i = 0; i < imp.Length; i += 4)
				{
					if (binPosition == FileHelper.GetInt(i, imp))
					{
						flag = true;
						break;
					}
				}
				if (flag)
				{
					bool flag2 = false;
					foreach (AssetEntry assetEntry in stream.AssetEntries)
					{
						if (assetEntry.TypeId == assetReferences[num].TypeId && assetEntry.InstanceId == assetReferences[num].InstanceId)
						{
							xmlAttribute.Value += stream.AssetNames[assetEntry.NameOffset].Split(':')[1];
							flag2 = true;
							break;
						}
					}
					if (!flag2 && referencedStreams != null)
					{
						foreach (SAGE.Stream.File referencedStream in referencedStreams)
						{
							foreach (AssetEntry assetEntry2 in referencedStream.AssetEntries)
							{
								if (assetEntry2.TypeId == assetReferences[num].TypeId && assetEntry2.InstanceId == assetReferences[num].InstanceId)
								{
									xmlAttribute.Value += referencedStream.AssetNames[assetEntry2.NameOffset].Split(':')[1];
									flag2 = true;
									break;
								}
							}
							if (flag2)
							{
								break;
							}
						}
					}
					if (!flag2)
					{
						xmlAttribute.Value += $"Asset not found in stream: [{assetReferences[num].TypeId:X08}:{assetReferences[num].InstanceId:X08}]";
					}
				}
				binPosition += 4;
				entryNode.Attributes.Append(xmlAttribute);
			}
			else if (type == typeof(EntryWeakReferenceType))
			{
				uint num2 = 0u;
				if ((baseEntry as EntryWeakReferenceType).AssetType != "BaseAssetType")
				{
					num2 = StringHasher.Hash((baseEntry as EntryWeakReferenceType).AssetType);
				}
				uint uInt2 = FileHelper.GetUInt(binPosition, bin);
				binPosition += 4;
				if (uInt2 != 0)
				{
					bool flag3 = false;
					foreach (AssetEntry assetEntry3 in stream.AssetEntries)
					{
						if ((num2 == 0 || assetEntry3.TypeId == num2) && assetEntry3.InstanceId == uInt2)
						{
							xmlAttribute.Value += stream.AssetNames[assetEntry3.NameOffset].Split(':')[1];
							flag3 = true;
							break;
						}
					}
					if (!flag3 && referencedStreams != null)
					{
						foreach (SAGE.Stream.File referencedStream2 in referencedStreams)
						{
							foreach (AssetEntry assetEntry4 in referencedStream2.AssetEntries)
							{
								if ((num2 == 0 || assetEntry4.TypeId == num2) && assetEntry4.InstanceId == uInt2)
								{
									xmlAttribute.Value += referencedStream2.AssetNames[assetEntry4.NameOffset].Split(':')[1];
									flag3 = true;
									break;
								}
							}
							if (flag3)
							{
								break;
							}
						}
					}
					if (!flag3)
					{
						xmlAttribute.Value += $"Asset not found in stream: [{uInt2:X08}]";
					}
				}
				entryNode.Attributes.Append(xmlAttribute);
			}
			else if (type == typeof(EntryType))
			{
				string empty = string.Empty;
				string empty2 = string.Empty;
				EntryType entryType = baseEntry as EntryType;
				foreach (BaseAssetType assetType7 in game.Assets.AssetTypes)
				{
					if (!(assetType7.id == entryType.AssetType))
					{
						continue;
					}
					Type type2 = assetType7.GetType();
					if (type2 == typeof(EnumAssetType))
					{
						EnumAssetType enumAssetType = assetType7 as EnumAssetType;
						xmlAttribute.Value = enumAssetType.GetValue(FileHelper.GetUInt(binPosition, bin));
						binPosition += 4;
					}
					else
					{
						if (!(type2 == typeof(FlagsAssetType)))
						{
							break;
						}
						FlagsAssetType flagsAssetType = assetType7 as FlagsAssetType;
						int num3 = flagsAssetType.NumSpans(game);
						uint[] array = new uint[num3];
						for (int j = 0; j < num3; j++)
						{
							array[j] = FileHelper.GetUInt(binPosition, bin);
							binPosition += 4;
						}
						bool flag4 = false;
						if (flagsAssetType.GetUsingAll(game))
						{
							flag4 = true;
							for (int k = 0; k < num3; k++)
							{
								if (array[k] != uint.MaxValue)
								{
									flag4 = false;
									break;
								}
							}
						}
						if (flag4)
						{
							xmlAttribute.Value += "ALL";
							break;
						}
						StringBuilder stringBuilder = new StringBuilder();
						for (int l = 0; l < num3; l++)
						{
							for (int m = 0; m < 32; m++)
							{
								if ((array[l] & (1 << m)) != 0)
								{
									stringBuilder.Append(flagsAssetType.GetValue(l, m, game));
									stringBuilder.Append(" ");
								}
							}
						}
						if (stringBuilder.Length != 0)
						{
							stringBuilder.Remove(stringBuilder.Length - 1, 1);
						}
						xmlAttribute.Value += stringBuilder.ToString();
					}
					break;
				}
				switch (entryType.AssetType)
				{
				case "String":
				{
					if (entryType.Default != null)
					{
						empty = entryType.Default;
					}
					int length = FileHelper.GetInt(binPosition, bin);
					binPosition += 4;
					int num4 = FileHelper.GetInt(binPosition, bin);
					binPosition += 4;
					if (num4 != 0)
					{
						xmlAttribute.Value += FileHelper.GetString(num4, bin, length);
						break;
					}
					return;
				}
				case "Byte":
					if (entryType.Default != null)
					{
						empty = entryType.Default;
					}
					empty2 = "0";
					xmlAttribute.Value += FileHelper.GetByte(binPosition, bin);
					binPosition++;
					break;
				case "Angle":
					if (entryType.Default != null)
					{
						empty = new Angle(entryType.Default).Value + "d";
					}
					empty2 = "0r";
					xmlAttribute.Value = xmlAttribute.Value + FileHelper.GetFloat(binPosition, bin) * 57.29578f + "d";
					binPosition += 4;
					break;
				case "Percentage":
					if (entryType.Default != null)
					{
						empty = new Percentage(entryType.Default).Value + "%";
					}
					empty2 = "0%";
					xmlAttribute.Value = xmlAttribute.Value + FileHelper.GetFloat(binPosition, bin) * 100f + "%";
					binPosition += 4;
					break;
				case "SageBool":
					if (entryType.Default != null)
					{
						empty = new SageBool(entryType.Default).Value.ToString();
					}
					empty2 = "False";
					xmlAttribute.Value += FileHelper.GetBool(binPosition, bin);
					binPosition++;
					break;
				case "SageInt":
					if (entryType.Default != null)
					{
						empty = entryType.Default;
					}
					empty2 = "0";
					xmlAttribute.Value += FileHelper.GetInt(binPosition, bin);
					binPosition += 4;
					break;
				case "SageReal":
					if (entryType.Default != null)
					{
						empty = new SageReal(entryType.Default).Value.ToString();
					}
					empty2 = "0";
					xmlAttribute.Value += FileHelper.GetFloat(binPosition, bin);
					binPosition += 4;
					break;
				case "SageUnsignedInt":
					if (entryType.Default != null)
					{
						empty = entryType.Default;
					}
					empty2 = "0";
					xmlAttribute.Value += FileHelper.GetUInt(binPosition, bin);
					binPosition += 4;
					break;
				case "SageUnsignedShort":
					if (entryType.Default != null)
					{
						empty = entryType.Default;
					}
					empty2 = "0";
					xmlAttribute.Value += FileHelper.GetUShort(binPosition, bin);
					binPosition += 2;
					break;
				case "Time":
					if (entryType.Default != null)
					{
						empty = new Time(entryType.Default).Value + "s";
					}
					empty2 = "0s";
					xmlAttribute.Value = xmlAttribute.Value + FileHelper.GetFloat(binPosition, bin) + "s";
					binPosition += 4;
					break;
				case "Velocity":
					if (entryType.Default != null)
					{
						empty = new Velocity(entryType.Default).Value.ToString();
					}
					empty2 = "0";
					xmlAttribute.Value += FileHelper.GetFloat(binPosition, bin) * 5f;
					binPosition += 4;
					break;
				}
				entryNode.Attributes.Append(xmlAttribute);
			}
			else if (type == typeof(EntryRelocationType))
			{
				string empty3 = string.Empty;
				int binPosition2 = FileHelper.GetInt(binPosition, bin);
				binPosition += 4;
				if (binPosition2 == 0)
				{
					return;
				}
				EntryRelocationType entryRelocationType = baseEntry as EntryRelocationType;
				foreach (BaseAssetType assetType8 in game.Assets.AssetTypes)
				{
					if (!(assetType8.id == entryRelocationType.AssetType))
					{
						continue;
					}
					Type type3 = assetType8.GetType();
					if (type3 == typeof(EnumAssetType))
					{
						EnumAssetType enumAssetType2 = assetType8 as EnumAssetType;
						xmlAttribute.Value += enumAssetType2.GetValue(FileHelper.GetUInt(binPosition2, bin));
						binPosition2 += 4;
					}
					else if (type3 == typeof(FlagsAssetType))
					{
						FlagsAssetType flagsAssetType2 = assetType8 as FlagsAssetType;
						int num5 = flagsAssetType2.NumSpans(game);
						uint[] array2 = new uint[num5];
						for (int n = 0; n < num5; n++)
						{
							array2[n] = FileHelper.GetUInt(binPosition2, bin);
							binPosition2 += 4;
						}
						StringBuilder stringBuilder2 = new StringBuilder();
						for (int num6 = 0; num6 < num5; num6++)
						{
							for (int num7 = 0; num7 < 32; num7++)
							{
								if ((array2[num6] & (1 << num7)) != 0)
								{
									stringBuilder2.Append(flagsAssetType2.GetValue(num6, num7, game));
									stringBuilder2.Append(" ");
								}
							}
						}
						if (stringBuilder2.Length != 0)
						{
							stringBuilder2.Remove(stringBuilder2.Length - 1, 1);
						}
						xmlAttribute.Value += stringBuilder2.ToString();
					}
					if (type3 == typeof(AssetType))
					{
						AssetType assetType = assetType8 as AssetType;
						BaseEntryType[] entries = assetType.Entries;
						foreach (BaseEntryType baseEntry2 in entries)
						{
							DecompileEntry(stream, referencedStreams, baseEntry2, document, xmlAttribute, assetReferences, bin, imp, relo, ref binPosition2);
						}
					}
					break;
				}
				switch (entryRelocationType.AssetType)
				{
				case "String":
				{
					int length2 = FileHelper.GetInt(binPosition2, bin);
					binPosition2 += 4;
					int num9 = FileHelper.GetInt(binPosition2, bin);
					if (num9 != 0)
					{
						xmlAttribute.Value = FileHelper.GetString(num9, bin, length2);
					}
					break;
				}
				case "Byte":
					empty3 = "0";
					xmlAttribute.Value += FileHelper.GetByte(binPosition2, bin);
					break;
				case "Angle":
					empty3 = "0r";
					xmlAttribute.Value = xmlAttribute.Value + FileHelper.GetFloat(binPosition2, bin) * 57.29578f + "d";
					break;
				case "Percentage":
					empty3 = "0%";
					xmlAttribute.Value = xmlAttribute.Value + FileHelper.GetFloat(binPosition2, bin) * 100f + "%";
					break;
				case "SageBool":
					empty3 = "False";
					xmlAttribute.Value += FileHelper.GetBool(binPosition2, bin);
					break;
				case "SageInt":
					empty3 = "0";
					xmlAttribute.Value += FileHelper.GetInt(binPosition2, bin);
					break;
				case "SageReal":
					empty3 = "0";
					xmlAttribute.Value += FileHelper.GetFloat(binPosition2, bin);
					break;
				case "SageUnsignedInt":
					empty3 = "0";
					xmlAttribute.Value += FileHelper.GetUInt(binPosition2, bin);
					break;
				case "SageUnsignedShort":
					empty3 = "0";
					xmlAttribute.Value += FileHelper.GetUShort(binPosition2, bin);
					break;
				case "Time":
					empty3 = "0s";
					xmlAttribute.Value = xmlAttribute.Value + FileHelper.GetFloat(binPosition2, bin) + "s";
					break;
				case "Velocity":
					empty3 = "0";
					xmlAttribute.Value += FileHelper.GetFloat(binPosition2, bin) * 5f;
					break;
				}
				entryNode.Attributes.Append(xmlAttribute);
			}
			else
			{
				if (!(type == typeof(EntryListType)))
				{
					return;
				}
				int num10 = FileHelper.GetInt(binPosition, bin);
				binPosition += 4;
				int num11 = FileHelper.GetInt(binPosition, bin);
				binPosition += 4;
				if (num11 == 0)
				{
					return;
				}
				EntryListType entryListType = baseEntry as EntryListType;
				for (int num12 = 0; num12 < num10; num12++)
				{
					switch (entryListType.AssetType)
					{
					case "String":
					{
						int length3 = FileHelper.GetInt(num11, bin);
						num11 += 4;
						int num13 = FileHelper.GetInt(num11, bin);
						num11 += 4;
						if (num13 != 0)
						{
							xmlAttribute.Value += FileHelper.GetString(num13, bin, length3);
						}
						break;
					}
					case "Byte":
						xmlAttribute.Value += FileHelper.GetByte(num11, bin);
						num11++;
						break;
					case "Angle":
						xmlAttribute.Value += FileHelper.GetFloat(num11, bin) + 114f;
						num11 += 4;
						break;
					case "Percentage":
						xmlAttribute.Value += FileHelper.GetFloat(num11, bin) + 37f;
						num11 += 4;
						break;
					case "SageBool":
						xmlAttribute.Value += FileHelper.GetBool(num11, bin);
						num11++;
						break;
					case "SageInt":
						xmlAttribute.Value += FileHelper.GetInt(num11, bin);
						num11 += 4;
						break;
					case "SageReal":
						xmlAttribute.Value += FileHelper.GetFloat(num11, bin);
						num11 += 4;
						break;
					case "SageUnsignedInt":
						xmlAttribute.Value += FileHelper.GetUInt(num11, bin);
						num11 += 4;
						break;
					case "SageUnsignedShort":
						xmlAttribute.Value += FileHelper.GetUShort(num11, bin);
						num11 += 2;
						break;
					case "Time":
						xmlAttribute.Value += FileHelper.GetFloat(num11, bin) + 115f;
						num11 += 4;
						break;
					}
					if (num12 < num10 - 1)
					{
						xmlAttribute.Value += " ";
					}
				}
				entryNode.Attributes.Append(xmlAttribute);
			}
		}
		else if (type == typeof(EntryPoidType))
		{
			uint uInt3 = FileHelper.GetUInt(binPosition, bin);
			binPosition += 4;
			if (uInt3 != 0)
			{
				entryNode.InnerXml += $"{uInt3:X08}";
			}
		}
		else if (type == typeof(EntryFileType))
		{
			int sourceIndex = FileHelper.GetInt(binPosition, bin);
			binPosition += 4;
			int num14 = FileHelper.GetInt(binPosition, bin);
			binPosition += 4;
			EntryFileType entryFileType = baseEntry as EntryFileType;
			string assetType2 = entryFileType.AssetType;
			string text = assetType2;
			if (text == "DDS")
			{
				byte[] array3 = new byte[num14];
				Array.Copy(bin, sourceIndex, array3, 0, num14);
				global::DDS.File file = new global::DDS.File(array3);
				FileStream fileStream = new FileStream("out.dds", FileMode.Create, FileAccess.Write);
				BinaryWriter binaryWriter = new BinaryWriter(fileStream);
				binaryWriter.Write(array3);
				binaryWriter.Flush();
				binaryWriter.Close();
				fileStream.Close();
			}
		}
		else if (type == typeof(EntryReferenceType))
		{
			int num15 = FileHelper.GetInt(binPosition, bin);
			if (game.ManifestVersion != 5)
			{
				num15--;
			}
			bool flag5 = false;
			for (int num16 = 0; num16 < imp.Length; num16 += 4)
			{
				if (binPosition == FileHelper.GetInt(num16, imp))
				{
					flag5 = true;
					break;
				}
			}
			if (flag5)
			{
				bool flag6 = false;
				foreach (AssetEntry assetEntry5 in stream.AssetEntries)
				{
					if (assetEntry5.TypeId == assetReferences[num15].TypeId && assetEntry5.InstanceId == assetReferences[num15].InstanceId)
					{
						entryNode.InnerXml = stream.AssetNames[assetEntry5.NameOffset].Split(':')[1];
						flag6 = true;
						break;
					}
				}
				if (!flag6 && referencedStreams != null)
				{
					foreach (SAGE.Stream.File referencedStream3 in referencedStreams)
					{
						foreach (AssetEntry assetEntry6 in referencedStream3.AssetEntries)
						{
							if (assetEntry6.TypeId == assetReferences[num15].TypeId && assetEntry6.InstanceId == assetReferences[num15].InstanceId)
							{
								entryNode.InnerXml = referencedStream3.AssetNames[assetEntry6.NameOffset].Split(':')[1];
								flag6 = true;
								break;
							}
						}
						if (flag6)
						{
							break;
						}
					}
				}
				if (!flag6)
				{
					entryNode.InnerXml = $"Asset not found in stream: [{assetReferences[num15].TypeId:X08}:{assetReferences[num15].InstanceId:X08}]";
				}
			}
			binPosition += 4;
		}
		else if (type == typeof(EntryWeakReferenceType))
		{
			uint num17 = 0u;
			if ((baseEntry as EntryWeakReferenceType).AssetType != "BaseAssetType")
			{
				num17 = StringHasher.Hash((baseEntry as EntryWeakReferenceType).AssetType);
			}
			uint uInt4 = FileHelper.GetUInt(binPosition, bin);
			binPosition += 4;
			if (uInt4 == 0)
			{
				return;
			}
			bool flag7 = false;
			foreach (AssetEntry assetEntry7 in stream.AssetEntries)
			{
				if ((num17 == 0 || assetEntry7.TypeId == num17) && assetEntry7.InstanceId == uInt4)
				{
					entryNode.InnerXml = stream.AssetNames[assetEntry7.NameOffset].Split(':')[1];
					flag7 = true;
					break;
				}
			}
			if (!flag7 && referencedStreams != null)
			{
				foreach (SAGE.Stream.File referencedStream4 in referencedStreams)
				{
					foreach (AssetEntry assetEntry8 in referencedStream4.AssetEntries)
					{
						if ((num17 == 0 || assetEntry8.TypeId == num17) && assetEntry8.InstanceId == uInt4)
						{
							entryNode.InnerXml = referencedStream4.AssetNames[assetEntry8.NameOffset].Split(':')[1];
							flag7 = true;
							break;
						}
					}
					if (flag7)
					{
						break;
					}
				}
			}
			if (!flag7)
			{
				entryNode.InnerXml = $"Asset not found in stream: [{uInt4:X08}]";
			}
		}
		else if (type == typeof(EntryType))
		{
			XmlNode xmlNode = document.CreateElement(baseEntry.id, "uri:ea.com:eala:asset");
			entryNode.AppendChild(xmlNode);
			EntryType entryType2 = baseEntry as EntryType;
			foreach (BaseAssetType assetType9 in game.Assets.AssetTypes)
			{
				if (!(assetType9.id == entryType2.AssetType))
				{
					continue;
				}
				Type type4 = assetType9.GetType();
				if (type4 == typeof(AssetType))
				{
					AssetType assetType3 = assetType9 as AssetType;
					BaseEntryType[] entries2 = assetType3.Entries;
					foreach (BaseEntryType baseEntry3 in entries2)
					{
						DecompileEntry(stream, referencedStreams, baseEntry3, document, xmlNode, assetReferences, bin, imp, relo, ref binPosition);
					}
				}
				return;
			}
			switch (entryType2.AssetType)
			{
			case "String":
			{
				int length4 = FileHelper.GetInt(binPosition, bin);
				binPosition += 4;
				int num19 = FileHelper.GetInt(binPosition, bin);
				binPosition += 4;
				if (num19 != 0)
				{
					xmlNode.InnerXml = FileHelper.GetString(num19, bin, length4);
				}
				break;
			}
			case "Byte":
				xmlNode.InnerXml = FileHelper.GetByte(binPosition, bin).ToString();
				binPosition++;
				break;
			case "Angle":
				xmlNode.InnerXml = FileHelper.GetFloat(binPosition, bin) * 57.29578f + "d";
				binPosition += 4;
				break;
			case "Percentage":
				xmlNode.InnerXml = FileHelper.GetFloat(binPosition, bin) * 100f + "%";
				binPosition += 4;
				break;
			case "SageBool":
				xmlNode.InnerXml = FileHelper.GetBool(binPosition, bin).ToString();
				binPosition++;
				break;
			case "SageInt":
				xmlNode.InnerXml = FileHelper.GetInt(binPosition, bin).ToString();
				binPosition += 4;
				break;
			case "SageReal":
				xmlNode.InnerXml = FileHelper.GetFloat(binPosition, bin).ToString();
				binPosition += 4;
				break;
			case "SageUnsignedInt":
				xmlNode.InnerXml = FileHelper.GetUInt(binPosition, bin).ToString();
				binPosition += 4;
				break;
			case "SageUnsignedShort":
				xmlNode.InnerXml = FileHelper.GetUShort(binPosition, bin).ToString();
				binPosition += 2;
				break;
			case "Time":
				xmlNode.InnerXml = FileHelper.GetFloat(binPosition, bin) + "s";
				binPosition += 4;
				break;
			case "Velocity":
				xmlNode.InnerXml = (FileHelper.GetFloat(binPosition, bin) * 5f).ToString();
				binPosition += 4;
				break;
			}
		}
		else if (type == typeof(EntryRelocationType))
		{
			int binPosition3 = FileHelper.GetInt(binPosition, bin);
			binPosition += 4;
			if (binPosition3 == 0)
			{
				return;
			}
			XmlNode xmlNode2 = document.CreateElement(baseEntry.id, "uri:ea.com:eala:asset");
			entryNode.AppendChild(xmlNode2);
			EntryRelocationType entryRelocationType2 = baseEntry as EntryRelocationType;
			foreach (BaseAssetType assetType10 in game.Assets.AssetTypes)
			{
				if (!(assetType10.id == entryRelocationType2.AssetType))
				{
					continue;
				}
				Type type5 = assetType10.GetType();
				if (type5 == typeof(EnumAssetType))
				{
					EnumAssetType enumAssetType3 = assetType10 as EnumAssetType;
					xmlNode2.InnerText += enumAssetType3.GetValue(FileHelper.GetUInt(binPosition3, bin));
					binPosition3 += 4;
				}
				else if (type5 == typeof(FlagsAssetType))
				{
					FlagsAssetType flagsAssetType3 = assetType10 as FlagsAssetType;
					int num20 = flagsAssetType3.NumSpans(game);
					uint[] array4 = new uint[num20];
					for (int num21 = 0; num21 < num20; num21++)
					{
						array4[num21] = FileHelper.GetUInt(binPosition3, bin);
						binPosition3 += 4;
					}
					StringBuilder stringBuilder3 = new StringBuilder();
					for (int num22 = 0; num22 < num20; num22++)
					{
						for (int num23 = 0; num23 < 32; num23++)
						{
							if ((array4[num22] & (1 << num23)) != 0)
							{
								stringBuilder3.Append(flagsAssetType3.GetValue(num22, num23, game));
								stringBuilder3.Append(" ");
							}
						}
					}
					if (stringBuilder3.Length != 0)
					{
						stringBuilder3.Remove(stringBuilder3.Length - 1, 1);
					}
					xmlNode2.InnerText += stringBuilder3.ToString();
				}
				else if (type5 == typeof(AssetType))
				{
					AssetType assetType4 = assetType10 as AssetType;
					BaseEntryType[] entries3 = assetType4.Entries;
					foreach (BaseEntryType baseEntry4 in entries3)
					{
						DecompileEntry(stream, referencedStreams, baseEntry4, document, xmlNode2, assetReferences, bin, imp, relo, ref binPosition3);
					}
				}
				return;
			}
			string empty4 = string.Empty;
			switch (entryRelocationType2.AssetType)
			{
			case "String":
			{
				int length5 = FileHelper.GetInt(binPosition3, bin);
				binPosition3 += 4;
				int num25 = FileHelper.GetInt(binPosition3, bin);
				if (num25 != 0)
				{
					xmlNode2.InnerXml = FileHelper.GetString(num25, bin, length5);
				}
				break;
			}
			case "Byte":
				empty4 = "0";
				xmlNode2.InnerXml += FileHelper.GetByte(binPosition3, bin);
				break;
			case "Angle":
				empty4 = "0r";
				xmlNode2.InnerXml = xmlNode2.InnerXml + FileHelper.GetFloat(binPosition3, bin) * 57.29578f + "d";
				break;
			case "Percentage":
				empty4 = "0%";
				xmlNode2.InnerXml = xmlNode2.InnerXml + FileHelper.GetFloat(binPosition3, bin) * 100f + "%";
				break;
			case "SageBool":
				empty4 = "False";
				xmlNode2.InnerXml += FileHelper.GetBool(binPosition3, bin);
				break;
			case "SageInt":
				empty4 = "0";
				xmlNode2.InnerXml += FileHelper.GetInt(binPosition3, bin);
				break;
			case "SageReal":
				empty4 = "0";
				xmlNode2.InnerXml += FileHelper.GetFloat(binPosition3, bin);
				break;
			case "SageUnsignedInt":
				empty4 = "0";
				xmlNode2.InnerXml += FileHelper.GetUInt(binPosition3, bin);
				break;
			case "SageUnsignedShort":
				empty4 = "0";
				xmlNode2.InnerXml += FileHelper.GetUShort(binPosition3, bin);
				break;
			case "Time":
				empty4 = "0s";
				xmlNode2.InnerXml = xmlNode2.InnerXml + FileHelper.GetFloat(binPosition3, bin) + "s";
				break;
			case "Velocity":
				empty4 = "0";
				xmlNode2.InnerXml += FileHelper.GetFloat(binPosition3, bin) * 5f;
				break;
			}
		}
		else if (type == typeof(EntryListType))
		{
			int num26 = FileHelper.GetInt(binPosition, bin);
			binPosition += 4;
			int binPosition4 = FileHelper.GetInt(binPosition, bin);
			binPosition += 4;
			if (binPosition4 == 0)
			{
				return;
			}
			EntryListType entryListType2 = baseEntry as EntryListType;
			foreach (BaseAssetType assetType11 in game.Assets.AssetTypes)
			{
				if (!(assetType11.id == entryListType2.AssetType))
				{
					continue;
				}
				Type type6 = assetType11.GetType();
				for (int num27 = 0; num27 < num26; num27++)
				{
					XmlNode xmlNode3 = document.CreateElement(baseEntry.id, "uri:ea.com:eala:asset");
					entryNode.AppendChild(xmlNode3);
					if (type6 == typeof(EnumAssetType))
					{
						EnumAssetType enumAssetType4 = assetType11 as EnumAssetType;
						xmlNode3.InnerText += enumAssetType4.GetValue(FileHelper.GetUInt(binPosition4, bin));
						binPosition4 += 4;
					}
					else if (type6 == typeof(FlagsAssetType))
					{
						FlagsAssetType flagsAssetType4 = assetType11 as FlagsAssetType;
						int num28 = flagsAssetType4.NumSpans(game);
						uint[] array5 = new uint[num28];
						for (int num29 = 0; num29 < num28; num29++)
						{
							array5[num29] = FileHelper.GetUInt(binPosition4, bin);
							binPosition4 += 4;
						}
						StringBuilder stringBuilder4 = new StringBuilder();
						for (int num30 = 0; num30 < num28; num30++)
						{
							for (int num31 = 0; num31 < 32; num31++)
							{
								if ((array5[num30] & (1 << num31)) != 0)
								{
									stringBuilder4.Append(flagsAssetType4.GetValue(num30, num31, game));
									stringBuilder4.Append(" ");
								}
							}
						}
						if (stringBuilder4.Length != 0)
						{
							stringBuilder4.Remove(stringBuilder4.Length - 1, 1);
						}
						xmlNode3.InnerText += stringBuilder4.ToString();
					}
					else if (type6 == typeof(AssetType))
					{
						AssetType assetType5 = assetType11 as AssetType;
						BaseEntryType[] entries4 = assetType5.Entries;
						foreach (BaseEntryType baseEntry5 in entries4)
						{
							DecompileEntry(stream, referencedStreams, baseEntry5, document, xmlNode3, assetReferences, bin, imp, relo, ref binPosition4);
						}
					}
				}
				return;
			}
			for (int num33 = 0; num33 < num26; num33++)
			{
				XmlNode xmlNode4 = document.CreateElement(baseEntry.id, "uri:ea.com:eala:asset");
				entryNode.AppendChild(xmlNode4);
				switch (entryListType2.AssetType)
				{
				case "String":
				{
					int length6 = FileHelper.GetInt(binPosition4, bin);
					binPosition4 += 4;
					int num34 = FileHelper.GetInt(binPosition4, bin);
					binPosition4 += 4;
					if (num34 != 0)
					{
						xmlNode4.InnerXml = FileHelper.GetString(num34, bin, length6);
					}
					break;
				}
				case "Byte":
					xmlNode4.InnerXml = FileHelper.GetByte(binPosition4, bin).ToString();
					binPosition4++;
					break;
				case "Angle":
					xmlNode4.InnerXml = FileHelper.GetFloat(binPosition4, bin) * 57.29578f + "d";
					binPosition4 += 4;
					break;
				case "Percentage":
					xmlNode4.InnerXml = FileHelper.GetFloat(binPosition4, bin) * 100f + "%";
					binPosition4 += 4;
					break;
				case "SageBool":
					xmlNode4.InnerXml = FileHelper.GetBool(binPosition4, bin).ToString();
					binPosition4++;
					break;
				case "SageInt":
					xmlNode4.InnerXml = FileHelper.GetInt(binPosition4, bin).ToString();
					binPosition4 += 4;
					break;
				case "SageReal":
					xmlNode4.InnerXml = FileHelper.GetFloat(binPosition4, bin).ToString();
					binPosition4 += 4;
					break;
				case "SageUnsignedInt":
					xmlNode4.InnerXml = FileHelper.GetUInt(binPosition4, bin).ToString();
					binPosition4 += 4;
					break;
				case "SageUnsignedShort":
					xmlNode4.InnerXml = FileHelper.GetUShort(binPosition4, bin).ToString();
					binPosition4 += 2;
					break;
				case "Time":
					xmlNode4.InnerXml = FileHelper.GetFloat(binPosition4, bin) + "s";
					binPosition4 += 4;
					break;
				case "Velocity":
					xmlNode4.InnerXml = (FileHelper.GetFloat(binPosition4, bin) * 5f).ToString();
					binPosition4 += 4;
					break;
				}
			}
		}
		else if (type == typeof(EntryChoiceType))
		{
			EntryChoiceType entryChoiceType = baseEntry as EntryChoiceType;
			int num35 = 0;
			int num36 = 0;
			if (entryChoiceType.MaxLength == 1)
			{
				num35 = 1;
				num36 = binPosition;
			}
			else
			{
				num35 = FileHelper.GetInt(binPosition, bin);
				binPosition += 4;
				num36 = FileHelper.GetInt(binPosition, bin);
				binPosition += 4;
			}
			for (int num37 = 0; num37 < num35; num37++)
			{
				int num38 = num36;
				if (entryChoiceType.MaxLength != 1)
				{
					num38 = FileHelper.GetInt(num36, bin);
					num36 += 4;
				}
				uint uInt5 = FileHelper.GetUInt(num38, bin);
				num38 += 4;
				EntryType[] entries5 = entryChoiceType.Entries;
				foreach (EntryType entryType3 in entries5)
				{
					if (StringHasher.Hash(entryType3.AssetType) == uInt5)
					{
						DecompileEntry(stream, referencedStreams, entryType3, document, entryNode, assetReferences, bin, imp, relo, ref num38);
						break;
					}
				}
			}
		}
		else
		{
			if (!(type == typeof(EntryInheritanceType)))
			{
				return;
			}
			EntryInheritanceType entryInheritanceType = baseEntry as EntryInheritanceType;
			bool flag8 = false;
			foreach (GameAssetType gameAssetType in game.Assets.GameAssetTypes)
			{
				if (!(gameAssetType.id == entryInheritanceType.AssetType))
				{
					continue;
				}
				flag8 = true;
				if (gameAssetType.Entries != null)
				{
					BaseEntryType[] entries6 = gameAssetType.Entries;
					foreach (BaseEntryType baseEntry6 in entries6)
					{
						DecompileEntry(stream, referencedStreams, baseEntry6, document, entryNode, assetReferences, bin, imp, relo, ref binPosition);
					}
					if (binPosition % 4 != 0)
					{
						binPosition += 4 - binPosition % 4;
					}
				}
				break;
			}
			if (flag8)
			{
				return;
			}
			foreach (BaseAssetType assetType12 in game.Assets.AssetTypes)
			{
				if (!(assetType12.id == entryInheritanceType.AssetType))
				{
					continue;
				}
				AssetType assetType6 = assetType12 as AssetType;
				if (assetType6.Entries != null)
				{
					BaseEntryType[] entries7 = assetType6.Entries;
					foreach (BaseEntryType baseEntry7 in entries7)
					{
						DecompileEntry(stream, referencedStreams, baseEntry7, document, entryNode, assetReferences, bin, imp, relo, ref binPosition);
					}
					if (binPosition % 4 != 0)
					{
						binPosition += 4 - binPosition % 4;
					}
				}
			}
		}
	}

	public static bool Decompile(out string output, GameDefinition game, SAGE.Stream.File stream, AssetEntry asset, List<AssetReference> assetReferences, byte[] bin, byte[] imp, byte[] relo, List<SAGE.Stream.File> referencedStreams = null)
	{
		if (bin.Length == 0)
		{
			output = "This asset is referenced from a base stream.";
			return false;
		}
		foreach (GameAssetType gameAssetType in game.Assets.GameAssetTypes)
		{
			if (gameAssetType.TypeHash != asset.TypeHash)
			{
				continue;
			}
			Thread.CurrentThread.CurrentCulture = CultureInfo.InvariantCulture;
			AssetCompiler.game = game;
			StringBuilder stringBuilder = new StringBuilder();
			XmlWriterSettings xmlWriterSettings = new XmlWriterSettings();
			xmlWriterSettings.Encoding = Encoding.UTF8;
			xmlWriterSettings.Indent = true;
			xmlWriterSettings.IndentChars = "\t";
			xmlWriterSettings.NewLineOnAttributes = true;
			XmlWriter w = XmlWriter.Create(stringBuilder, xmlWriterSettings);
			XmlDocument xmlDocument = new XmlDocument();
			XmlNode xmlNode = xmlDocument.CreateElement("AssetDeclaration", "uri:ea.com:eala:asset");
			xmlDocument.AppendChild(xmlNode);
			XmlNode xmlNode2 = xmlDocument.CreateElement(gameAssetType.id, "uri:ea.com:eala:asset");
			xmlNode.AppendChild(xmlNode2);
			XmlAttribute xmlAttribute = xmlDocument.CreateAttribute("id");
			xmlNode2.Attributes.Append(xmlAttribute);
			xmlAttribute.Value = stream.AssetNames[asset.NameOffset].Split(':')[1];
			int binPosition = 4;
			if (gameAssetType.Runtime == null)
			{
				BaseEntryType[] entries = gameAssetType.Entries;
				foreach (BaseEntryType baseEntry in entries)
				{
					DecompileEntry(stream, referencedStreams, baseEntry, xmlDocument, xmlNode2, assetReferences, bin, imp, relo, ref binPosition);
				}
			}
			else
			{
				bool flag = true;
				if (gameAssetType.HasSpecialCompileHandling)
				{
					string directoryName = Path.GetDirectoryName(Assembly.GetEntryAssembly().Location);
					CSharpCodeProvider cSharpCodeProvider = new CSharpCodeProvider(new Dictionary<string, string> { { "CompilerVersion", "v4.0" } });
					CompilerParameters compilerParameters = new CompilerParameters();
					compilerParameters.GenerateExecutable = false;
					compilerParameters.GenerateInMemory = true;
					compilerParameters.IncludeDebugInformation = true;
					compilerParameters.CompilerOptions = "-unsafe";
					compilerParameters.ReferencedAssemblies.Add("System.dll");
					compilerParameters.ReferencedAssemblies.Add("System.Xml.dll");
					compilerParameters.ReferencedAssemblies.Add(directoryName + Path.DirectorySeparatorChar + "Files.dll");
					compilerParameters.ReferencedAssemblies.Add(directoryName + Path.DirectorySeparatorChar + "Dds.dll");
					compilerParameters.ReferencedAssemblies.Add(directoryName + Path.DirectorySeparatorChar + "SAGE.dll");
					compilerParameters.ReferencedAssemblies.Add(directoryName + Path.DirectorySeparatorChar + "SAGE.Compiler.dll");
					compilerParameters.ReferencedAssemblies.Add(directoryName + Path.DirectorySeparatorChar + "SAGE.Stream.dll");
					CompilerResults compilerResults = CachedHandler(cSharpCodeProvider, compilerParameters, string.Format("{0}{1}Games{1}{2}{1}{3}.cs", directoryName, Path.DirectorySeparatorChar, game.id, gameAssetType.id));
					if (!compilerResults.Errors.HasErrors)
					{
						Assembly compiledAssembly = compilerResults.CompiledAssembly;
						Type[] types = compiledAssembly.GetTypes();
						Type[] array = types;
						foreach (Type type in array)
						{
							if (type.IsSubclassOf(typeof(CompileHandler)))
							{
								CompileHandler compileHandler = compiledAssembly.CreateInstance(type.FullName) as CompileHandler;
								if (compileHandler.HasSpecialDecompileHandling())
								{
									flag = false;
									compileHandler.Decompile(stream, referencedStreams, xmlDocument, xmlNode2, assetReferences, bin, imp, relo);
								}
								break;
							}
						}
					}
					else
					{
						int num = 1;
					}
				}
				if (flag)
				{
					XmlComment newChild = xmlDocument.CreateComment(" Runtime Export! ");
					xmlNode.InsertBefore(newChild, xmlNode2);
					BaseEntryType[] entries2 = gameAssetType.Runtime.Entries;
					foreach (BaseEntryType baseEntry2 in entries2)
					{
						DecompileEntry(stream, referencedStreams, baseEntry2, xmlDocument, xmlNode2, assetReferences, bin, imp, relo, ref binPosition);
					}
				}
			}
			xmlDocument.Save(w);
			stringBuilder.Replace("utf-16", "utf-8");
			output = stringBuilder.ToString();
			return true;
		}
		output = "Assets of this type are not defined. Maybe you tried to load an outdated version.";
		return false;
	}

	public static bool Compile(Uri baseUri, AssetDeclaration file, GameDefinition game, out string ErrorDescription, Func<string, bool> setAsset, bool isTempAsset = false)
	{
		if (file.Elements != null)
		{
			XmlElement[] elements = file.Elements;
			foreach (XmlElement xmlElement in elements)
			{
				foreach (GameAssetType gameAssetType in game.Assets.GameAssetTypes)
				{
					if (!gameAssetType.id.Equals(xmlElement.LocalName))
					{
						continue;
					}
					if (gameAssetType.TypeHash == 0)
					{
						break;
					}
					Asset asset = new Asset(gameAssetType.id, gameAssetType.TypeHash, xmlElement.Attributes["id"].Value, StreamCompiler.GetRandom(), file.Source);
					asset.IsNew = true;
					setAsset(gameAssetType.id + ":" + asset.Name);
					int position = 4;
					int length = gameAssetType.GetLength(game);
					asset.Binary = new BinaryAsset(length + 4);
					if (gameAssetType.HasSpecialCompileHandling)
					{
						string directoryName = Path.GetDirectoryName(Assembly.GetEntryAssembly().Location);
						CSharpCodeProvider cSharpCodeProvider = new CSharpCodeProvider(new Dictionary<string, string> { { "CompilerVersion", "v4.0" } });
						CompilerParameters compilerParameters = new CompilerParameters();
						compilerParameters.GenerateExecutable = false;
						compilerParameters.GenerateInMemory = true;
						compilerParameters.IncludeDebugInformation = true;
						compilerParameters.CompilerOptions = "-unsafe";
						compilerParameters.ReferencedAssemblies.Add("System.dll");
						compilerParameters.ReferencedAssemblies.Add("System.Xml.dll");
						compilerParameters.ReferencedAssemblies.Add(directoryName + Path.DirectorySeparatorChar + "Files.dll");
						compilerParameters.ReferencedAssemblies.Add(directoryName + Path.DirectorySeparatorChar + "Dds.dll");
						compilerParameters.ReferencedAssemblies.Add(directoryName + Path.DirectorySeparatorChar + "SAGE.dll");
						compilerParameters.ReferencedAssemblies.Add(directoryName + Path.DirectorySeparatorChar + "SAGE.Compiler.dll");
						compilerParameters.ReferencedAssemblies.Add(directoryName + Path.DirectorySeparatorChar + "SAGE.Stream.dll");
						CompilerResults compilerResults = CachedHandler(cSharpCodeProvider, compilerParameters, string.Format("{0}{1}Games{1}{2}{1}{3}.cs", directoryName, Path.DirectorySeparatorChar, game.id, gameAssetType.id));
						if (compilerResults.Errors.HasErrors)
						{
							CompilerError compilerError = compilerResults.Errors[compilerResults.Errors.Count - 1];
							ErrorDescription = $"{gameAssetType.id}.cs Line: {compilerError.Line}: {compilerError.ErrorText}";
							return false;
						}
						Assembly compiledAssembly = compilerResults.CompiledAssembly;
						Type[] types = compiledAssembly.GetTypes();
						Type[] array = types;
						foreach (Type type in array)
						{
							if (type.IsSubclassOf(typeof(CompileHandler)))
							{
								CompileHandler compileHandler = compiledAssembly.CreateInstance(type.FullName) as CompileHandler;
								if (!compileHandler.Compile(gameAssetType, baseUri, asset.Binary, xmlElement, game, asset.Name, ref position, out ErrorDescription))
								{
									return false;
								}
								break;
							}
						}
					}
					else if (gameAssetType.Runtime != null)
					{
						if (gameAssetType.Runtime.Entries != null)
						{
							BaseEntryType[] entries = gameAssetType.Runtime.Entries;
							foreach (BaseEntryType baseEntryType in entries)
							{
								if (!baseEntryType.Compile(baseUri, asset.Binary, xmlElement, game, asset.Name, ref position, out ErrorDescription))
								{
									return false;
								}
							}
						}
					}
					else if (gameAssetType.Entries != null)
					{
						BaseEntryType[] entries2 = gameAssetType.Entries;
						foreach (BaseEntryType baseEntryType2 in entries2)
						{
							if (!baseEntryType2.Compile(baseUri, asset.Binary, xmlElement, game, asset.Name, ref position, out ErrorDescription))
							{
								return false;
							}
						}
					}
					if (isTempAsset)
					{
						TempAssets.Add(gameAssetType.id + ":" + asset.Name, asset);
						break;
					}
					List<uint[]> list = new List<uint[]>();
					asset.Binary.GatherReferences(list);
					asset.AssetReferences.AddRange(list);
					Assets.Add(gameAssetType.id + ":" + asset.Name, asset);
					break;
				}
			}
		}
		ErrorDescription = string.Empty;
		return true;
	}
}
