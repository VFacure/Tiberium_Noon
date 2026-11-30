using System;
using System.Xml;
using Files;
using SAGE.Types;
using SAGE.WrathEdXML.AssetDefinition;

namespace SAGE;

public class EntryType : BaseEntryType
{
	protected const string NotSupportedAssetTypeAttribute = "Critical Error: {0}.AttributeType:{1} not supported!";

	protected const string NotImplementedAssetTypeAttribute = "Critical Error: {0}.AttributeType:{1} not implemented!";

	protected const string NotSupportedAssetTypeElement = "Critical Error: {0}.ElementType:{1} not supported!";

	protected const string NotImplementedAssetTypeElement = "Critical Error: {0}.ElementType:{1} not implemented!";

	public string AssetType { get; protected set; }

	public string Default { get; protected set; }

	public string Description { get; protected set; }

	public EntryType(SAGE.WrathEdXML.AssetDefinition.EntryType entry)
		: base(entry)
	{
		AssetType = entry.AssetType;
		Default = entry.Default;
		Description = entry.Description;
	}

	public override bool Compile(Uri baseUri, BinaryAsset asset, XmlNode node, GameDefinition game, string trace, ref int position, out string ErrorDescription)
	{
		if (base.IsVoid)
		{
			int num = 4 - (position & 3);
			if (num != 0)
			{
				if (Default != null)
				{
					for (int i = 0; i < num; i++)
					{
						asset.Content[position++ + i] = byte.Parse(Default);
					}
				}
				else
				{
					position += num;
				}
			}
			ErrorDescription = string.Empty;
			return true;
		}
		bool flag = false;
		if (base.IsAttribute)
		{
			string text = null;
			foreach (XmlAttribute attribute in node.Attributes)
			{
				if (attribute.Name == base.id)
				{
					flag = true;
					text = attribute.Value;
					break;
				}
			}
			if (text == null && Default != null)
			{
				text = Default;
			}
			switch (AssetType)
			{
			case "String":
			{
				if (text == null)
				{
					position += 8;
					break;
				}
				int length = text.Length;
				FileHelper.SetInt(length, position, asset.Content);
				position += 4;
				length += 4 - (length & 3);
				BinaryAsset binaryAsset = new BinaryAsset(length);
				FileHelper.SetString(text, 0, binaryAsset.Content);
				asset.SubAssets.Add(position, binaryAsset);
				position += 4;
				break;
			}
			case "Byte":
				if (text != null)
				{
					FileHelper.SetByte(byte.Parse(text), position, asset.Content);
				}
				position++;
				break;
			case "Angle":
				if (text != null)
				{
					Angle angle = new Angle(text);
					FileHelper.SetFloat(angle.Value, position, asset.Content);
				}
				position += 4;
				break;
			case "Percentage":
				if (text != null)
				{
					Percentage percentage = new Percentage(text);
					FileHelper.SetFloat(percentage.Value, position, asset.Content);
				}
				position += 4;
				break;
			case "SageBool":
				if (text != null)
				{
					SageBool sageBool = new SageBool(text);
					FileHelper.SetBool(sageBool.Value, position, asset.Content);
				}
				position++;
				break;
			case "SageInt":
				if (text != null)
				{
					SageInt sageInt = new SageInt(text);
					FileHelper.SetInt(sageInt.Value, position, asset.Content);
				}
				position += 4;
				break;
			case "SageReal":
				if (text != null)
				{
					SageReal sageReal = new SageReal(text);
					FileHelper.SetFloat(sageReal.Value, position, asset.Content);
				}
				position += 4;
				break;
			case "SageUnsignedInt":
				if (text != null)
				{
					SageUnsignedInt sageUnsignedInt = new SageUnsignedInt(text);
					FileHelper.SetUInt(sageUnsignedInt.Value, position, asset.Content);
				}
				position += 4;
				break;
			case "SageUnsignedShort":
				if (text != null)
				{
					SageUnsignedShort sageUnsignedShort = new SageUnsignedShort(text);
					FileHelper.SetUShort(sageUnsignedShort.Value, position, asset.Content);
				}
				position += 2;
				break;
			case "Time":
				if (text != null)
				{
					Time time = new Time(text);
					FileHelper.SetFloat(time.Value, position, asset.Content);
				}
				position += 4;
				break;
			case "Velocity":
				if (text != null)
				{
					Velocity velocity = new Velocity(text);
					FileHelper.SetFloat(velocity.Value, position, asset.Content);
				}
				position += 4;
				break;
			default:
			{
				bool flag2 = false;
				foreach (BaseAssetType assetType5 in game.Assets.AssetTypes)
				{
					if (!(assetType5.id == AssetType))
					{
						continue;
					}
					flag2 = true;
					Type type = assetType5.GetType();
					if (type == typeof(EnumAssetType))
					{
						if (text != null)
						{
							EnumAssetType enumAssetType = assetType5 as EnumAssetType;
							FileHelper.SetUInt(enumAssetType.GetValue(text), position, asset.Content);
						}
						position += 4;
						break;
					}
					if (type == typeof(FlagsAssetType))
					{
						FlagsAssetType flagsAssetType = assetType5 as FlagsAssetType;
						int num2 = flagsAssetType.NumSpans(game);
						if (text != null)
						{
							string[] array = text.Split(' ');
							if (flagsAssetType.GetUsingAll(game) && array[0] == "ALL")
							{
								for (int j = 0; j < num2; j++)
								{
									FileHelper.SetUInt(uint.MaxValue, position + (j << 2), asset.Content);
								}
							}
							else
							{
								string[] array2 = array;
								foreach (string value in array2)
								{
									uint[] value2 = flagsAssetType.GetValue(value, game);
									if (value2 != null)
									{
										FileHelper.SetUInt(FileHelper.GetUInt((int)(position + (value2[0] << 2)), asset.Content) | value2[1], (int)(position + (value2[0] << 2)), asset.Content);
									}
								}
							}
						}
						position += num2 << 2;
						break;
					}
					ErrorDescription = $"Critical Error: {typeof(EntryType).Name}.AttributeType:{AssetType} not supported!";
					return false;
				}
				if (!flag2)
				{
					ErrorDescription = $"Critical Error: {typeof(EntryType).Name}.AttributeType:{AssetType} not implemented!";
					return false;
				}
				break;
			}
			}
		}
		else
		{
			foreach (XmlNode childNode in node.ChildNodes)
			{
				if (!(childNode.Name == base.id))
				{
					continue;
				}
				flag = true;
				if (AssetType != "String" && AssetType != "Byte" && AssetType != "Angle" && AssetType != "Percentage" && AssetType != "SageBool" && AssetType != "SageInt" && AssetType != "SageReal" && AssetType != "SageUnsignedInt" && AssetType != "SageUnsignedShort" && AssetType != "Time" && AssetType != "Velocity")
				{
					foreach (BaseAssetType assetType6 in game.Assets.AssetTypes)
					{
						if (!(assetType6.id == AssetType))
						{
							continue;
						}
						AssetType assetType = assetType6 as AssetType;
						if (assetType.Entries != null)
						{
							trace = trace + "." + base.id;
							BaseEntryType[] entries = assetType.Entries;
							foreach (BaseEntryType baseEntryType in entries)
							{
								if (!baseEntryType.Compile(baseUri, asset, childNode, game, trace, ref position, out ErrorDescription))
								{
									return false;
								}
							}
						}
						ErrorDescription = string.Empty;
						return true;
					}
					ErrorDescription = $"Critical Error: {typeof(EntryType).Name}.ElementType:{AssetType} not implemented!";
					return false;
				}
				string text2 = childNode.InnerXml;
				if (text2 == string.Empty && Default != null)
				{
					text2 = Default;
				}
				switch (AssetType)
				{
				case "String":
				{
					int length2 = text2.Length;
					FileHelper.SetInt(length2, position, asset.Content);
					position += 4;
					length2 += 4 - (length2 & 3);
					BinaryAsset binaryAsset2 = new BinaryAsset(length2);
					FileHelper.SetString(text2, 0, binaryAsset2.Content);
					asset.SubAssets.Add(position, binaryAsset2);
					position += 4;
					break;
				}
				case "Byte":
					if (text2 != string.Empty)
					{
						FileHelper.SetByte(byte.Parse(text2), position, asset.Content);
					}
					position++;
					break;
				case "Angle":
					if (text2 != string.Empty)
					{
						Angle angle2 = new Angle(text2);
						FileHelper.SetFloat(angle2.Value, position, asset.Content);
					}
					position += 4;
					break;
				case "Percentage":
					if (text2 != string.Empty)
					{
						Percentage percentage2 = new Percentage(text2);
						FileHelper.SetFloat(percentage2.Value, position, asset.Content);
					}
					position += 4;
					break;
				case "SageBool":
					if (text2 != string.Empty)
					{
						SageBool sageBool2 = new SageBool(text2);
						FileHelper.SetBool(sageBool2.Value, position, asset.Content);
					}
					position++;
					break;
				case "SageInt":
					if (text2 != string.Empty)
					{
						SageInt sageInt2 = new SageInt(text2);
						FileHelper.SetInt(sageInt2.Value, position, asset.Content);
					}
					position += 4;
					break;
				case "SageReal":
					if (text2 != string.Empty)
					{
						SageReal sageReal2 = new SageReal(text2);
						FileHelper.SetFloat(sageReal2.Value, position, asset.Content);
					}
					position += 4;
					break;
				case "SageUnsignedInt":
					if (text2 != string.Empty)
					{
						SageUnsignedInt sageUnsignedInt2 = new SageUnsignedInt(text2);
						FileHelper.SetUInt(sageUnsignedInt2.Value, position, asset.Content);
					}
					position += 4;
					break;
				case "SageUnsignedShort":
					if (text2 != string.Empty)
					{
						SageUnsignedShort sageUnsignedShort2 = new SageUnsignedShort(text2);
						FileHelper.SetUShort(sageUnsignedShort2.Value, position, asset.Content);
					}
					position += 2;
					break;
				case "Time":
					if (text2 != string.Empty)
					{
						Time time2 = new Time(text2);
						FileHelper.SetFloat(time2.Value, position, asset.Content);
					}
					position += 4;
					break;
				case "Velocity":
					if (text2 != string.Empty)
					{
						Velocity velocity2 = new Velocity(text2);
						FileHelper.SetFloat(velocity2.Value, position, asset.Content);
					}
					position += 4;
					break;
				}
				break;
			}
			if (!flag)
			{
				if (AssetType != "String" && AssetType != "Byte" && AssetType != "Angle" && AssetType != "Percentage" && AssetType != "SageBool" && AssetType != "SageInt" && AssetType != "SageReal" && AssetType != "SageUnsignedInt" && AssetType != "SageUnsignedShort" && AssetType != "Time" && AssetType != "Velocity")
				{
					foreach (BaseAssetType assetType7 in game.Assets.AssetTypes)
					{
						if (!(assetType7.id == AssetType))
						{
							continue;
						}
						AssetType assetType2 = assetType7 as AssetType;
						if (Default != null && assetType2.Entries != null)
						{
							XmlDocument xmlDocument = new XmlDocument();
							XmlNode xmlNode2 = xmlDocument.CreateElement(base.id);
							trace = trace + "." + base.id;
							string[] array3 = Default.Split(',');
							int m = 0;
							if (assetType2.Entries[m].GetType() == typeof(EntryInheritanceType))
							{
								string assetType3 = (assetType2.Entries[m] as EntryInheritanceType).AssetType;
								foreach (BaseAssetType assetType8 in game.Assets.AssetTypes)
								{
									if (assetType8.id == assetType3)
									{
										AssetType assetType4 = assetType8 as AssetType;
										for (; m < array3.Length; m++)
										{
											XmlAttribute xmlAttribute2 = xmlDocument.CreateAttribute(assetType4.Entries[m].id);
											xmlAttribute2.Value = array3[m];
											xmlNode2.Attributes.Append(xmlAttribute2);
										}
										break;
									}
								}
								int num3 = 1;
								while (m < array3.Length)
								{
									XmlAttribute xmlAttribute3 = xmlDocument.CreateAttribute(assetType2.Entries[num3].id);
									xmlAttribute3.Value = array3[m];
									xmlNode2.Attributes.Append(xmlAttribute3);
									m++;
									num3++;
								}
							}
							else
							{
								for (; m < array3.Length; m++)
								{
									XmlAttribute xmlAttribute4 = xmlDocument.CreateAttribute(assetType2.Entries[m].id);
									xmlAttribute4.Value = array3[m];
									xmlNode2.Attributes.Append(xmlAttribute4);
								}
							}
							BaseEntryType[] entries2 = assetType2.Entries;
							foreach (BaseEntryType baseEntryType2 in entries2)
							{
								if (!baseEntryType2.Compile(baseUri, asset, xmlNode2, game, trace, ref position, out ErrorDescription))
								{
									return false;
								}
							}
						}
						else
						{
							position += assetType2.GetLength(game);
						}
						break;
					}
				}
				else
				{
					switch (AssetType)
					{
					case "String":
						position += 8;
						break;
					case "Angle":
					case "Percentage":
					case "SageInt":
					case "SageReal":
					case "SageUnsignedInt":
					case "Time":
					case "Velocity":
						position += 4;
						break;
					case "SageUnsignedShort":
						position += 2;
						break;
					case "Byte":
					case "SageBool":
						position++;
						break;
					}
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
		ErrorDescription = string.Empty;
		return true;
	}
}
