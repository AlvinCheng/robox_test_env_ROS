import cv2
import numpy as np
import sys

#HSV直方图比较法
#创建直方图
def create_rgb_hist(image):
  h, w, c = image.shape
  rgbhist = np.zeros([16 * 16 * 16, 1], np.float32)
  bsize = 256 / 16
  for row in range(h):
    for col in range(w):
      b = image[row, col, 0]
      g = image[row, col, 1]
      r = image[row, col, 2]
      index = int(b / bsize) * 16 * 16 + int(g / bsize) * 16 + int(r / bsize)
      rgbhist[int(index), 0] += 1
  return rgbhist
#最终比较
def hist_compare(hist1, hist2):
  match1 = cv2.compareHist(hist1, hist2, cv2.HISTCMP_BHATTACHARYYA)
  match2 = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
  match3 = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CHISQR)
  #print("bar: %s, simialar: %s, kar: %s" % (match1, match2, match3))
  return match2
#将HSV的V通道均一化
def handle_img(img):
  img = cv2.resize(img, (100, 100))
  img = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
  img[:, :, 2] = cv2.equalizeHist(img[:, :, 2])
  img = cv2.cvtColor(img, cv2.COLOR_HSV2BGR)
  return img


# 均值哈希算法
def aHash(img):
  # 缩放为8*8
  img = cv2.resize(img, (8, 8))
  # 转换为灰度图
  gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
  # s为像素和初值为0，hash_str为hash值初值为''
  s = 0
  hash_str = ''
  # 遍历累加求像素和
  for i in range(8):
      for j in range(8):
          s = s + gray[i, j]
  # 求平均灰度
  avg = s / 64
  # 灰度大于平均值为1相反为0生成图片的hash值
  for i in range(8):
      for j in range(8):
          if gray[i, j] > avg:
              hash_str = hash_str + '1'
          else:
              hash_str = hash_str + '0'
  return hash_str


# 差值感知算法
def dHash(img):
  # 缩放8*8
  img = cv2.resize(img, (9, 8))
  # 转换灰度图
  gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
  hash_str = ''
  # 每行前一个像素大于后一个像素为1，相反为0，生成哈希
  for i in range(8):
      for j in range(8):
          if gray[i, j] > gray[i, j + 1]:
              hash_str = hash_str + '1'
          else:
              hash_str = hash_str + '0'
  return hash_str


# 感知哈希算法(pHash)
def pHash(img):
  # 缩放32*32
  img = cv2.resize(img, (32, 32))  # , interpolation=cv2.INTER_CUBIC

  # 转换为灰度图
  gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
  # 将灰度图转为浮点型，再进行dct变换
  dct = cv2.dct(np.float32(gray))
  # opencv实现的掩码操作
  dct_roi = dct[0:8, 0:8]

  hash = []
  avreage = np.mean(dct_roi)
  for i in range(dct_roi.shape[0]):
      for j in range(dct_roi.shape[1]):
          if dct_roi[i, j] > avreage:
              hash.append(1)
          else:
              hash.append(0)
  return hash

def get_forground_mask(img):
  img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
  ret, img_bin = cv2.threshold(img_gray, 127, 255, cv2.THRESH_BINARY)
  contours, hierarchy = cv2.findContours(img_bin, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
  img_mask = np.zeros(img.shape, np.uint8)
  cv2.drawContours(img_mask, contours, -1, (255, 255, 255), -1)
  return img_mask

# 通过得到RGB每个通道的直方图来计算相似度
def classify_hist_with_split(image1, image2, size=(256, 256)):
  # 将图像resize后，分离为RGB三个通道，再计算每个通道的相似值
  image1 = cv2.resize(image1, size)
  image2 = cv2.resize(image2, size)
  sub_image1 = cv2.split(image1)
  sub_image2 = cv2.split(image2)
  img1_mask = get_forground_mask(image1)
  img2_mask = get_forground_mask(image2)
  sub_data = 0
  for im1, im2 in zip(sub_image1, sub_image2):
      sub_data += calculate(im1, im2, img1_mask, img2_mask)
  sub_data = sub_data / 3
  return sub_data


# 计算单通道的直方图的相似值
def calculate(image1, image2, img1_mask, img2_mask):
  hist1 = cv2.calcHist([image1], [0], img1_mask, [256], [0.0, 255.0])
  hist2 = cv2.calcHist([image2], [0], img2_mask, [256], [0.0, 255.0])
  # 计算直方图的重合度
  degree = 0
  for i in range(len(hist1)):
      if hist1[i] != hist2[i]:
          degree = degree + \
              (1 - abs(hist1[i] - hist2[i]) / max(hist1[i], hist2[i]))
      else:
          degree = degree + 1
  degree = degree / len(hist1)
  return degree


# Hash值对比
def cmpHash(hash1, hash2):
  n = 0
  # hash长度不同则返回-1代表传参出错
  if len(hash1) != len(hash2):
      return -1
  # 遍历判断
  for i in range(len(hash1)):
      # 不相等则n计数+1，n最终为相似度
      if hash1[i] != hash2[i]:
          n = n + 1
  return n


def img_similarity(img1, img2):
  hash1 = aHash(img1)
  hash2 = aHash(img2)
  n = cmpHash(hash1, hash2)
  print('均值哈希算法相似度：', 1 - n/64)

  hash1 = dHash(img1)
  hash2 = dHash(img2)
  n = cmpHash(hash1, hash2)
  print('差值哈希算法相似度：', 1 - n/64)

  hash1 = pHash(img1)
  hash2 = pHash(img2)
  n = cmpHash(hash1, hash2)
  print('感知哈希算法相似度：', 1 - n/64)

  n = classify_hist_with_split(img1, img2)
  print('三直方图算法相似度：', n)


if __name__ == '__main__':
  image1 = cv2.imread(sys.argv[1])
  image2 = cv2.imread(sys.argv[2])
  if sys.argv[3] == "1":
    print('Compare cropped image')
    height, width, channels = image1.shape
    start_row, start_col = int(height/5), int(width/5)
    end_row, end_col = int(height-height/5), int(width - width/5)
    image1 = image1[start_row:end_row, start_col:end_col]

    height, width, channels = image2.shape
    start_row, start_col = int(height/5), int(width/5)
    end_row, end_col = int(height-height/5), int(width - width/5)
    image2 = image2[start_row:end_row, start_col:end_col]
  similary = img_similarity(image1, image2)
    
  cv2.imshow('image1', image1)
  cv2.imshow('image2', image2)
    
  cv2.waitKey(0)
  cv2.destroyAllWindows()