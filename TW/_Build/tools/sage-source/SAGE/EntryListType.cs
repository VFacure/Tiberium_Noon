using System;
using System.Collections.Generic;
using System.Xml;
using Files;
using SAGE.Types;
using SAGE.WrathEdXML.AssetDefinition;

namespace SAGE;

public class EntryListType : BaseEntryType
{
	private const string LessThenMinElements = "Critical Error:\n{0} has less then {1} {2} elements.";

	private const string MoreThenMaxElements = "Critical Error:\n{0} has more then {1} {2} elements.";

	public string AssetType { get; protected set; }

	public string Description { get; protected set; }

	public int MinLength { get; protected set; }

	public int MaxLength { get; protected set; }

	public EntryListType(SAGE.WrathEdXML.AssetDefinition.EntryListType entry)
		: base(entry)
	{
		AssetType = entry.AssetType;
		Description = entry.Description;
		MinLength = entry.MinLength;
		MaxLength = entry.MaxLength;
	}

	public override bool Compile(Uri baseUri, BinaryAsset asset, XmlNode node, GameDefinition game, string trace, ref int position, out string ErrorDescription)
	{
		if (base.IsAttribute)
		{
			bool flag = false;
			string[] array = null;
			foreach (XmlAttribute attribute in node.Attributes)
			{
				if (attribute.Name == base.id)
				{
					flag = true;
					array = attribute.Value.Split(' ');
					break;
				}
			}
			if (flag)
			{
				if (array.Length < MinLength)
				{
					ErrorDescription = $"Critical Error:\n{trace} has less then {MinLength} {base.id} elements.";
					return false;
				}
				if (MaxLength != 0 && array.Length > MaxLength)
				{
					ErrorDescription = $"Critical Error:\n{trace} has more then {MaxLength} {base.id} elements.";
					return false;
				}
				if (array.Length != 0)
				{
					FileHelper.SetInt(array.Length, position, asset.Content);
					position += 4;
					trace = trace + "." + base.id;
					BinaryAsset binaryAsset = null;
					int position2 = 0;
					switch (AssetType)
					{
					case "String":
					{
						binaryAsset = new BinaryAsset(array.Length * 8);
						asset.SubAssets.Add(position, binaryAsset);
						string[] array7 = array;
						foreach (string text in array7)
						{
							int length = text.Length;
							FileHelper.SetInt(length, position2, binaryAsset.Content);
							position2 += 4;
							length += 4 - (length & 3);
							BinaryAsset binaryAsset2 = new BinaryAsset(length);
							FileHelper.SetString(text, 0, binaryAsset2.Content);
							binaryAsset.SubAssets.Add(position2, binaryAsset2);
							position2 += 4;
						}
						break;
					}
					case "Byte":
					{
						int num7 = 4 - (array.Length & 3);
						binaryAsset = ((num7 != 4) ? new BinaryAsset(array.Length + num7) : new BinaryAsset(array.Length));
						asset.SubAssets.Add(position, binaryAsset);
						string[] array10 = array;
						foreach (string s in array10)
						{
							FileHelper.SetByte(byte.Parse(s), position2, binaryAsset.Content);
							position2++;
						}
						break;
					}
					case "Angle":
					{
						binaryAsset = new BinaryAsset(array.Length * 4);
						asset.SubAssets.Add(position, binaryAsset);
						string[] array12 = array;
						foreach (string source9 in array12)
						{
							Angle angle = new Angle(source9);
							FileHelper.SetFloat(angle.Value, position2, binaryAsset.Content);
							position2 += 4;
						}
						break;
					}
					case "Percentage":
					{
						binaryAsset = new BinaryAsset(array.Length * 4);
						asset.SubAssets.Add(position, binaryAsset);
						string[] array5 = array;
						foreach (string source4 in array5)
						{
							Percentage percentage = new Percentage(source4);
							FileHelper.SetFloat(percentage.Value, position2, binaryAsset.Content);
							position2 += 4;
						}
						break;
					}
					case "SageBool":
					{
						int num4 = 4 - (array.Length & 3);
						binaryAsset = ((num4 != 4) ? new BinaryAsset(array.Length + num4) : new BinaryAsset(array.Length));
						asset.SubAssets.Add(position, binaryAsset);
						string[] array8 = array;
						foreach (string source6 in array8)
						{
							SageBool sageBool = new SageBool(source6);
							FileHelper.SetBool(sageBool.Value, position2, binaryAsset.Content);
							position2++;
						}
						break;
					}
					case "SageInt":
					{
						binaryAsset = new BinaryAsset(array.Length * 4);
						asset.SubAssets.Add(position, binaryAsset);
						string[] array9 = array;
						foreach (string source7 in array9)
						{
							SageInt sageInt = new SageInt(source7);
							FileHelper.SetInt(sageInt.Value, position2, binaryAsset.Content);
							position2 += 4;
						}
						break;
					}
					case "SageReal":
					{
						binaryAsset = new BinaryAsset(array.Length * 4);
						asset.SubAssets.Add(position, binaryAsset);
						string[] array3 = array;
						foreach (string source2 in array3)
						{
							SageReal sageReal = new SageReal(source2);
							FileHelper.SetFloat(sageReal.Value, position2, binaryAsset.Content);
							position2 += 4;
						}
						break;
					}
					case "SageUnsignedInt":
					{
						binaryAsset = new BinaryAsset(array.Length * 4);
						asset.SubAssets.Add(position, binaryAsset);
						string[] array11 = array;
						foreach (string source8 in array11)
						{
							SageUnsignedInt sageUnsignedInt = new SageUnsignedInt(source8);
							FileHelper.SetUInt(sageUnsignedInt.Value, position2, binaryAsset.Content);
							position2 += 4;
						}
						break;
					}
					case "SageUnsignedShort":
					{
						int num = 2 - (array.Length & 1);
						binaryAsset = ((num != 2) ? new BinaryAsset((array.Length + num) * 2) : new BinaryAsset(array.Length * 2));
						asset.SubAssets.Add(position, binaryAsset);
						string[] array6 = array;
						foreach (string source5 in array6)
						{
							SageUnsignedShort sageUnsignedShort = new SageUnsignedShort(source5);
							FileHelper.SetUShort(sageUnsignedShort.Value, position2, binaryAsset.Content);
							position2 += 2;
						}
						break;
					}
					case "Time":
					{
						binaryAsset = new BinaryAsset(array.Length * 4);
						asset.SubAssets.Add(position, binaryAsset);
						string[] array4 = array;
						foreach (string source3 in array4)
						{
							Time time = new Time(source3);
							FileHelper.SetFloat(time.Value, position2, binaryAsset.Content);
							position2 += 4;
						}
						break;
					}
					case "Velocity":
					{
						binaryAsset = new BinaryAsset(array.Length * 4);
						asset.SubAssets.Add(position, binaryAsset);
						string[] array2 = array;
						foreach (string source in array2)
						{
							Velocity velocity = new Velocity(source);
							FileHelper.SetFloat(velocity.Value, position2, binaryAsset.Content);
							position2 += 4;
						}
						break;
					}
					default:
						foreach (BaseAssetType assetType3 in game.Assets.AssetTypes)
						{
							if (!(assetType3.id == AssetType))
							{
								continue;
							}
							AssetType assetType = assetType3 as AssetType;
							binaryAsset = new BinaryAsset(array.Length * assetType.GetLength(game));
							asset.SubAssets.Add(position, binaryAsset);
							for (int i = 0; i < array.Length; i++)
							{
								XmlDocument xmlDocument = new XmlDocument();
								XmlNode xmlNode = xmlDocument.CreateAttribute(base.id);
								xmlNode.Value = array[i];
								BaseEntryType[] entries = assetType.Entries;
								foreach (BaseEntryType baseEntryType in entries)
								{
									if (!baseEntryType.Compile(baseUri, binaryAsset, xmlNode, game, trace, ref position2, out ErrorDescription))
									{
										return false;
									}
								}
							}
							break;
						}
						break;
					}
					position += 4;
				}
				else
				{
					position += 8;
				}
			}
			else
			{
				if (base.IsRequired)
				{
					ErrorDescription = $"Critical Error: The required attribute {base.id} was not found in:\n{trace}";
					return false;
				}
				position += 8;
			}
		}
		else
		{
			List<XmlNode> list = new List<XmlNode>();
			foreach (XmlNode childNode in node.ChildNodes)
			{
				if (childNode.Name == base.id)
				{
					list.Add(childNode);
				}
			}
			if (list.Count < MinLength)
			{
				ErrorDescription = $"Critical Error:\n{trace} has less then {MinLength} {base.id} elements.";
				return false;
			}
			if (MaxLength != 0 && list.Count > MaxLength)
			{
				ErrorDescription = $"Critical Error:\n{trace} has more then {MaxLength} {base.id} elements.";
				return false;
			}
			if (list.Count != 0)
			{
				FileHelper.SetInt(list.Count, position, asset.Content);
				position += 4;
				trace = trace + "." + base.id;
				BinaryAsset binaryAsset3 = null;
				int position3 = 0;
				switch (AssetType)
				{
				case "String":
				{
					binaryAsset3 = new BinaryAsset(list.Count * 8);
					asset.SubAssets.Add(position, binaryAsset3);
					for (int num19 = 0; num19 < list.Count; num19++)
					{
						string innerText6 = list[num19].InnerText;
						int length2 = innerText6.Length;
						FileHelper.SetInt(length2, position3, binaryAsset3.Content);
						position3 += 4;
						length2 += 4 - (length2 & 3);
						BinaryAsset binaryAsset4 = new BinaryAsset(length2);
						FileHelper.SetString(innerText6, 0, binaryAsset4.Content);
						binaryAsset3.SubAssets.Add(position3, binaryAsset4);
						position3 += 4;
					}
					break;
				}
				case "Byte":
				{
					int num23 = 4 - (list.Count & 3);
					binaryAsset3 = ((num23 != 4) ? new BinaryAsset(list.Count + num23) : new BinaryAsset(list.Count));
					asset.SubAssets.Add(position, binaryAsset3);
					for (int num24 = 0; num24 < list.Count; num24++)
					{
						string innerText9 = list[num24].InnerText;
						FileHelper.SetByte(byte.Parse(innerText9), position3, binaryAsset3.Content);
						position3++;
					}
					break;
				}
				case "Angle":
				{
					binaryAsset3 = new BinaryAsset(list.Count * 4);
					asset.SubAssets.Add(position, binaryAsset3);
					for (int num26 = 0; num26 < list.Count; num26++)
					{
						string innerText11 = list[num26].InnerText;
						Angle angle2 = new Angle(innerText11);
						FileHelper.SetFloat(angle2.Value, position3, binaryAsset3.Content);
						position3 += 4;
					}
					break;
				}
				case "Percentage":
				{
					binaryAsset3 = new BinaryAsset(list.Count * 4);
					asset.SubAssets.Add(position, binaryAsset3);
					for (int num16 = 0; num16 < list.Count; num16++)
					{
						string innerText4 = list[num16].InnerText;
						Percentage percentage2 = new Percentage(innerText4);
						FileHelper.SetFloat(percentage2.Value, position3, binaryAsset3.Content);
						position3 += 4;
					}
					break;
				}
				case "SageBool":
				{
					int num20 = 4 - (list.Count & 3);
					binaryAsset3 = ((num20 != 4) ? new BinaryAsset(list.Count + num20) : new BinaryAsset(list.Count));
					asset.SubAssets.Add(position, binaryAsset3);
					for (int num21 = 0; num21 < list.Count; num21++)
					{
						string innerText7 = list[num21].InnerText;
						SageBool sageBool2 = new SageBool(innerText7);
						FileHelper.SetBool(sageBool2.Value, position3, binaryAsset3.Content);
						position3++;
					}
					break;
				}
				case "SageInt":
				{
					binaryAsset3 = new BinaryAsset(list.Count * 4);
					asset.SubAssets.Add(position, binaryAsset3);
					for (int num22 = 0; num22 < list.Count; num22++)
					{
						string innerText8 = list[num22].InnerText;
						SageInt sageInt2 = new SageInt(innerText8);
						FileHelper.SetInt(sageInt2.Value, position3, binaryAsset3.Content);
						position3 += 4;
					}
					break;
				}
				case "SageReal":
				{
					binaryAsset3 = new BinaryAsset(list.Count * 4);
					asset.SubAssets.Add(position, binaryAsset3);
					for (int num14 = 0; num14 < list.Count; num14++)
					{
						string innerText2 = list[num14].InnerText;
						SageReal sageReal2 = new SageReal(innerText2);
						FileHelper.SetFloat(sageReal2.Value, position3, binaryAsset3.Content);
						position3 += 4;
					}
					break;
				}
				case "SageUnsignedInt":
				{
					binaryAsset3 = new BinaryAsset(list.Count * 4);
					asset.SubAssets.Add(position, binaryAsset3);
					for (int num25 = 0; num25 < list.Count; num25++)
					{
						string innerText10 = list[num25].InnerText;
						SageUnsignedInt sageUnsignedInt2 = new SageUnsignedInt(innerText10);
						FileHelper.SetUInt(sageUnsignedInt2.Value, position3, binaryAsset3.Content);
						position3 += 4;
					}
					break;
				}
				case "SageUnsignedShort":
				{
					int num17 = 2 - (list.Count & 1);
					binaryAsset3 = ((num17 != 2) ? new BinaryAsset((list.Count + num17) * 2) : new BinaryAsset(list.Count * 2));
					asset.SubAssets.Add(position, binaryAsset3);
					for (int num18 = 0; num18 < list.Count; num18++)
					{
						string innerText5 = list[num18].InnerText;
						SageUnsignedShort sageUnsignedShort2 = new SageUnsignedShort(innerText5);
						FileHelper.SetUShort(sageUnsignedShort2.Value, position3, binaryAsset3.Content);
						position3 += 2;
					}
					break;
				}
				case "Time":
				{
					binaryAsset3 = new BinaryAsset(list.Count * 4);
					asset.SubAssets.Add(position, binaryAsset3);
					for (int num15 = 0; num15 < list.Count; num15++)
					{
						string innerText3 = list[num15].InnerText;
						Time time2 = new Time(innerText3);
						FileHelper.SetFloat(time2.Value, position3, binaryAsset3.Content);
						position3 += 4;
					}
					break;
				}
				case "Velocity":
				{
					binaryAsset3 = new BinaryAsset(list.Count * 4);
					asset.SubAssets.Add(position, binaryAsset3);
					for (int num13 = 0; num13 < list.Count; num13++)
					{
						string innerText = list[num13].InnerText;
						Velocity velocity2 = new Velocity(innerText);
						FileHelper.SetFloat(velocity2.Value, position3, binaryAsset3.Content);
						position3 += 4;
					}
					break;
				}
				default:
					foreach (BaseAssetType assetType4 in game.Assets.AssetTypes)
					{
						if (!(assetType4.id == AssetType))
						{
							continue;
						}
						AssetType assetType2 = assetType4 as AssetType;
						binaryAsset3 = new BinaryAsset(list.Count * assetType2.GetLength(game));
						asset.SubAssets.Add(position, binaryAsset3);
						for (int num11 = 0; num11 < list.Count; num11++)
						{
							BaseEntryType[] entries2 = assetType2.Entries;
							foreach (BaseEntryType baseEntryType2 in entries2)
							{
								if (!baseEntryType2.Compile(baseUri, binaryAsset3, list[num11], game, trace, ref position3, out ErrorDescription))
								{
									return false;
								}
							}
						}
						break;
					}
					break;
				}
				position += 4;
			}
			else
			{
				position += 8;
			}
		}
		ErrorDescription = string.Empty;
		return true;
	}
}
